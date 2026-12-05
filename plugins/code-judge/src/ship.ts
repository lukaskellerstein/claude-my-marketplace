// The Ship angle, script only: can the product run on a machine that is not the developer's? One way to deploy that
// exists and works is enough. More infrastructure never adds a point: a Helm chart scores the same as a compose file.
import path from 'node:path';
import { testCommands } from './adapters.js';
import { unitFiles } from './map.js';
import { type Check, containerEngine } from './runs.js';
import { type Unit, loadRun } from './types.js';
import { q, read, readJson, sh, sha, tail, walk, write, writeJson } from './util.js';

type Scored = Check & { score: number | null }; // 0 to 1, or null for n/a

const name = (f: string) => path.posix.basename(f);
const isDockerfile = (f: string) => /^(Dockerfile|Containerfile)(\..+)?$/.test(name(f)) || /\.dockerfile$/i.test(name(f));
const isCompose = (f: string) => /^(docker-)?compose(\..+)?\.ya?ml$/.test(name(f));
const HOST = ['fly.toml', 'render.yaml', 'Procfile', 'vercel.json', 'netlify.toml', 'app.yaml', 'railway.json', 'railway.toml'];
const isCi = (f: string) => /^\.github\/workflows\/[^/]+\.ya?ml$/.test(f) || ['.gitlab-ci.yml', 'Jenkinsfile', 'azure-pipelines.yml', 'bitbucket-pipelines.yml'].includes(f) || f === '.circleci/config.yml';
// A secret is a literal value under a name that ends with a secret word. A name that points at a secret
// (`secretKeyRef`, `secretName`, `passwordFile`) does not end with one, and a value that is a reference is no literal.
const SECRET =
  /(?:password|passwd|token|api[_-]?key|private[_-]?key|secret[_-]?key|access[_-]?key|client[_-]?secret|_secret)["']?\s*[:=]\s*["']?(?!\$|\{|\[|<|\*|null\b|true\b|false\b|none\b|change-?me\b|example\b|placeholder\b|xxx|your[-_]|file:|\/run\/secrets|\/var\/run|\/etc\/)([^\s"'#,}]{6,})/i;
const KEY = /-----BEGIN [A-Z ]*PRIVATE KEY-----|AKIA[0-9A-Z]{16}/;

const UNREACHABLE = /no such host|dial tcp|i\/o timeout|server misbehaving|connection refused|unauthorized|access denied|denied:|TLS handshake|certificate/i;

const INSTRUCTIONS = new Set(['FROM', 'RUN', 'CMD', 'LABEL', 'MAINTAINER', 'EXPOSE', 'ENV', 'ADD', 'COPY', 'ENTRYPOINT', 'VOLUME', 'USER', 'WORKDIR', 'ARG', 'ONBUILD', 'STOPSIGNAL', 'HEALTHCHECK', 'SHELL']);
/**
 * The own check of a Dockerfile: it starts with FROM, and every instruction is one that exists. So a Dockerfile always
 * has a Valid check, and a second definition (a chart, a compose file) cannot add points by making Valid apply.
 */
export function dockerfileProblem(text: string): string | undefined {
  const instructions: string[] = [];
  let continued = false;
  let heredoc: string | undefined;
  for (const raw of text.split('\n')) {
    const line = raw.trim();
    if (heredoc) {
      if (line === heredoc) heredoc = undefined;
      continue;
    }
    if (!line || line.startsWith('#')) continue;
    if (!continued) instructions.push(line.split(/\s+/)[0].toUpperCase());
    heredoc = /<<-?["']?(\w+)["']?/.exec(line)?.[1];
    continued = line.endsWith('\\') && !heredoc;
  }
  const unknown = instructions.find((i) => !INSTRUCTIONS.has(i));
  if (unknown) return `\`${unknown}\` is no instruction`;
  if (instructions.find((i) => i !== 'ARG') !== 'FROM') return 'it does not start with FROM';
  return undefined;
}

export function findDefinitions(root: string, files: string[]) {
  const charts = files.filter((f) => name(f) === 'Chart.yaml').map((f) => path.posix.dirname(f));
  const inChart = (f: string) => charts.some((c) => f.startsWith(`${c}/`));
  const k8s = files.filter((f) => /\.ya?ml$/.test(f) && !inChart(f) && !isCompose(f) && !isCi(f) && !f.startsWith('.github/')).filter((f) => {
    const text = read(path.join(root, f));
    return /^apiVersion:/m.test(text) && /^kind:/m.test(text);
  });
  return {
    dockerfiles: files.filter(isDockerfile).sort((a, b) => a.split('/').length - b.split('/').length),
    compose: files.filter(isCompose),
    helm: charts,
    k8s,
    terraform: [...new Set(files.filter((f) => f.endsWith('.tf')).map((f) => path.posix.dirname(f)))],
    host: files.filter((f) => HOST.includes(f)),
    ci: files.filter(isCi),
  };
}

export async function ship(out: string): Promise<string> {
  const { run, P, rubric } = loadRun(out);
  const units: Unit[] = readJson(P.map).units;
  const files = walk(P.clean, new Set(rubric.ignore));
  const defs = findDefinitions(P.clean, files);
  const log = (file: string, text: string) => {
    const target = path.join(P.evidence, 'ship', file);
    write(target, text);
    return path.relative(P.out, target);
  };
  const checks: Record<string, Scored> = {};
  const defined = [...defs.dockerfiles, ...defs.compose, ...defs.helm, ...defs.k8s, ...defs.terraform, ...defs.host];

  // CI stands alone: a pipeline that runs the tests.
  const known = units.flatMap((u) => testCommands(u.adapter, path.join(P.clean, u.path), unitFiles(u, units, files)).map((c) => c.cmd.replace(/^(npm|pnpm|yarn) (run )?/, '')));
  const generic = /\b(npm (run )?test|pnpm (run )?test|yarn (run )?test|pytest|go test|make test|cargo test|node --test|vitest|jest|tox|playwright test)\b/;
  const ciTexts = defs.ci.map((f) => read(path.join(P.clean, f)));
  const runsTests = ciTexts.some((t) => generic.test(t) || known.some((k) => k.length > 3 && t.includes(k)));
  checks.ci = !defs.ci.length
    ? { status: 'fail', score: 0, note: 'no pipeline file' }
    : runsTests
      ? { status: 'pass', score: 1, note: `${defs.ci[0]} runs the tests` }
      : { status: 'fail', score: rubric.ship.ci_without_tests / 20, note: `${defs.ci[0]} runs no test` };

  if (!defined.length) {
    // No deployment definition: the four checks are 0. They are not n/a.
    for (const key of ['present', 'builds', 'valid', 'safe']) checks[key] = { status: 'fail', score: 0, note: 'no deployment definition' };
    writeJson(P.ship, { definitions: defs, checks });
    return 'ship: no deployment definition' + (defs.ci.length ? `, CI: ${checks.ci.note}` : ', no CI');
  }
  checks.present = { status: 'pass', score: 1, note: defined.slice(0, 4).join(', ') };

  const engine = containerEngine();

  // Builds: the image builds, and the container answers.
  if (!defs.dockerfiles.length) checks.builds = { status: 'n/a', score: null, note: 'no image to build' };
  else if (!engine) checks.builds = { status: 'n/a', score: null, note: 'no container engine runs on this machine' };
  else {
    const built: { file: string; tag: string }[] = [];
    const failed: { file: string; evidence: string }[] = [];
    const unreachable: string[] = [];
    for (const file of defs.dockerfiles.slice(0, 3)) {
      const tag = `code-judge-${sha(P.out + file).slice(0, 12)}`;
      const dir = path.posix.dirname(file);
      // With the docker-container build driver an image stays in the build cache unless `--load` is given.
      const build = `${engine} build -q ${engine === 'docker' ? '--load ' : ''}-t ${tag} -f ${q(file)}`;
      let r = sh(`${build} ${q(dir)}`, { cwd: P.clean, timeout: 1200 });
      // A Dockerfile in a sub folder often builds from the root.
      if (r.code !== 0 && dir !== '.') r = sh(`${build} .`, { cwd: P.clean, timeout: 1200 });
      if (r.code === 0) built.push({ file, tag });
      // A base image in a registry that this machine cannot reach (a cluster registry, a private one) says nothing
      // about the file: the machine is the cause.
      else if (UNREACHABLE.test(r.out + r.err)) unreachable.push(file);
      else failed.push({ file, evidence: log(`build-${sha(file).slice(0, 6)}.txt`, `${file}\nexit ${r.code}\n${tail(r.out + r.err, 60)}`) });
    }
    const notTried = unreachable.length ? `; not tried: ${unreachable.join(', ')} (the base image is in a registry that this machine cannot reach)` : '';
    if (!built.length && !failed.length) checks.builds = { status: 'n/a', score: null, note: `${unreachable.join(', ')}: the base image is in a registry that this machine cannot reach` };
    else if (failed.length) checks.builds = { status: 'fail', score: built.length / (built.length + failed.length), note: `${failed.map((f) => f.file).join(', ')} does not build${notTried}`, evidence: failed[0].evidence };

    else {
      const first = built[0];
      const port = /^\s*EXPOSE\s+(\d+)/im.exec(read(path.join(P.clean, first.file)))?.[1];
      if (!port) checks.builds = { status: 'pass', score: 1, note: `${built.map((b) => b.file).join(', ')} builds; no EXPOSE, so no answer to check${notTried}` };
      else {
        const started = sh(`${engine} run -d -p 127.0.0.1::${port} ${first.tag}`, { timeout: 120 });
        const id = started.code === 0 ? (started.out.trim().split('\n').pop() ?? '') : '';
        const hostPort = id ? /:(\d+)\s*$/m.exec(sh(`${engine} port ${id} ${port}`).out)?.[1] : undefined;
        let healthPath = '/';
        try {
          healthPath = new URL(run.result?.start?.health ?? 'http://x/').pathname;
        } catch {
          /* the root path */
        }
        let answered = false;
        const since = Date.now();
        while (hostPort && !answered && Date.now() - since < rubric.timeouts.start * 1000) {
          try {
            answered = (await fetch(`http://localhost:${hostPort}${healthPath}`, { signal: AbortSignal.timeout(3000), redirect: 'manual' })).status < 500;
          } catch {
            await new Promise((resolve) => setTimeout(resolve, 500));
          }
        }
        const logs = id ? sh(`${engine} logs ${id}`) : started;
        const evidence = log('container.txt', `${first.file} → port ${port} → host port ${hostPort ?? 'none'}\n${tail(logs.out + logs.err, 40)}`);
        if (id) sh(`${engine} rm -f ${id}`);
        checks.builds = answered
          ? { status: 'pass', score: 1, note: `${first.file} builds, and the container answers on port ${port}${notTried}`, evidence }
          : { status: 'fail', score: 0.5, note: `${id ? `${first.file} builds, but the container does not answer on port ${port} in ${rubric.timeouts.start} seconds` : `${first.file} builds, but the container does not start`}: ${tail(logs.out + logs.err, 1).trim().slice(0, 160) || 'no output'}${notTried}`, evidence };
      }
    }
    for (const b of built) sh(`${engine} rmi -f ${b.tag}`);
  }

  // Valid: every definition passes its own check.
  const valid: { what: string; ok: boolean; text: string }[] = [];
  const skipped: string[] = [];
  for (const file of defs.dockerfiles) {
    const problem = dockerfileProblem(read(path.join(P.clean, file)));
    valid.push({ what: file, ok: !problem, text: problem ?? '' });
  }
  for (const file of defs.compose) {
    if (engine && sh(`${engine} compose version`, { timeout: 20 }).code === 0) {
      const r = sh(`${engine} compose -f ${q(file)} config -q`, { cwd: P.clean, timeout: 60 });
      valid.push({ what: file, ok: r.code === 0, text: r.out + r.err });
    } else skipped.push(`${file} (no compose tool)`);
  }
  for (const chart of defs.helm) {
    if (sh('command -v helm').code === 0) {
      const r = sh(`helm lint ${q(chart)}`, { cwd: P.clean, timeout: 120 });
      valid.push({ what: chart, ok: r.code === 0, text: r.out + r.err });
    } else skipped.push(`${chart} (no helm)`);
  }
  if (defs.k8s.length) {
    const r = engine ? sh(`${engine} run --rm -v ${q(P.clean)}:/m:ro ${rubric.tools.kubeconform_image} -summary -ignore-missing-schemas ${defs.k8s.map((f) => q(`/m/${f}`)).join(' ')}`, { timeout: 300 }) : undefined;
    if (r && /Summary:/.test(r.out + r.err)) valid.push({ what: `${defs.k8s.length} manifests`, ok: r.code === 0, text: r.out + r.err });
    else skipped.push(`${defs.k8s.length} manifests (kubeconform did not run)`);
  }
  for (const dir of defs.terraform) {
    if (sh('command -v terraform').code === 0) {
      const r = sh('terraform init -backend=false -input=false >/dev/null 2>&1; terraform validate -no-color', { cwd: path.join(P.clean, dir), timeout: 300 });
      valid.push({ what: dir, ok: r.code === 0, text: r.out + r.err });
    } else skipped.push(`${dir} (no terraform)`);
  }
  const bad = valid.filter((v) => !v.ok);
  checks.valid = !valid.length
    ? { status: 'n/a', score: null, note: skipped.length ? `not checked: ${skipped.join(', ')}` : 'this definition has no check of its own' }
    : { status: bad.length ? 'fail' : 'pass', score: (valid.length - bad.length) / valid.length, note: bad.length ? `${bad.map((b) => b.what).join(', ')} does not pass its check` : `${valid.map((v) => v.what).join(', ')} pass`, evidence: bad.length ? log('valid.txt', bad.map((b) => `${b.what}\n${tail(b.text, 30)}`).join('\n\n')) : undefined };

  // Safe: no secret in a definition file, no root user, a fixed tag on the base image.
  const defFiles = [...defs.dockerfiles, ...defs.compose, ...defs.k8s, ...defs.host, ...files.filter((f) => defs.helm.some((c) => f.startsWith(`${c}/`)) || defs.terraform.some((d) => path.posix.dirname(f) === d && /\.(tf|tfvars)$/.test(f)))];
  const secrets = defFiles.flatMap((f) => read(path.join(P.clean, f)).split('\n').map((text, i) => ((SECRET.test(text) && !/^\s*(#|\/\/)/.test(text)) || KEY.test(text) ? `${f}:${i + 1}` : '')).filter(Boolean));
  const parts: Record<string, boolean | null> = { 'no secret': secrets.length === 0, 'not root': null, 'fixed tag': null };
  if (defs.dockerfiles.length) {
    const texts = defs.dockerfiles.map((f) => read(path.join(P.clean, f)));
    parts['not root'] = texts.every((t) => {
      const user = [...t.matchAll(/^\s*USER\s+(\S+)/gim)].pop()?.[1];
      return !!user && !/^(root|0)(:|$)/.test(user);
    });
    parts['fixed tag'] = texts.every((t) => {
      const stages = [...t.matchAll(/^\s*FROM\s+(?:--\S+\s+)*(\S+)(?:\s+AS\s+(\S+))?/gim)];
      const aliases = new Set(stages.map((s) => s[2]?.toLowerCase()).filter(Boolean));
      return stages.every(([, image]) => image === 'scratch' || aliases.has(image.toLowerCase()) || image.includes('@sha256:') || image.includes('$') || (/:[^/]+$/.test(image) && !image.endsWith(':latest')));
    });
  } else if (defs.k8s.length || defs.helm.length) {
    const texts = files.filter((f) => defs.k8s.includes(f) || defs.helm.some((c) => f.startsWith(`${c}/`))).map((f) => read(path.join(P.clean, f))).join('\n');
    parts['not root'] = /runAsNonRoot:\s*true|runAsUser:\s*[1-9]/.test(texts);
  }
  const judged = Object.entries(parts).filter(([, ok]) => ok !== null);
  const misses = judged.filter(([, ok]) => !ok).map(([what]) => what);
  checks.safe = {
    status: misses.length ? 'fail' : 'pass',
    score: (judged.length - misses.length) / judged.length,
    note: misses.length ? `missing: ${misses.join(', ')}${secrets.length ? ` (${secrets.slice(0, 3).join(', ')})` : ''}` : judged.map(([what]) => what).join(', '),
  };

  writeJson(P.ship, { definitions: defs, checks, engine, skipped });
  return ['present', 'builds', 'valid', 'safe', 'ci'].map((key) => `${key}: ${checks[key].status} — ${checks[key].note}`).join('\n');
}
