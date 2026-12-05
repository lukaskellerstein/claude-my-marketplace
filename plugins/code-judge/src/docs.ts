// The Docs angle, the part a script can do. The scan: which files are docs, which are records of the history, and
// which references in code font lead nowhere. The run: the commands that the docs give, in a fresh tree.
import fs from 'node:fs';
import path from 'node:path';
import { isCode } from './adapters.js';
import { down, portBusy, portStaysBusy, portOf, startProduct, stopProduct, waitForUrl } from './runs.js';
import { type Rubric, type Unit, loadRun } from './types.js';
import { JudgeError, asRepo, copyFiles, exists, isText, matchAny, read, readIf, readJson, sh, tail, walk, write, writeJson } from './util.js';

export interface DocsScan {
  files: { path: string; lines: number; kind: 'doc' | 'record' }[];
  records: string[];
  references: { checked: number; dead: { file: string; line: number; ref: string; type: string }[]; share: number };
  unitsNotNamed: string[];
}

const DOC_EXT = /\.(md|mdx|rst|adoc|txt)$/i;
const FILE_EXT = /\.(md|json|ya?ml|toml|tsx?|jsx?|mjs|cjs|py|go|sh|sql|css|html|lock|cfg|ini|env|command)$/i;

export function scanDocs(root: string, files: string[], units: Unit[], rubric: Rubric): DocsScan {
  const isRecord = (f: string) => matchAny(f, rubric.docs.records) && (DOC_EXT.test(f) || /\.ya?ml$/.test(f) || /CHANGELOG/i.test(f));
  const isDoc = (f: string) => (matchAny(f, rubric.docs.files) && (DOC_EXT.test(f) || !path.extname(f))) || (DOC_EXT.test(f) && !f.includes('/'));
  const docFiles = files
    .filter((f) => !matchAny(f, rubric.docs.machinery) && (isRecord(f) || isDoc(f)) && isText(path.join(root, f)))
    .map((f) => ({ path: f, lines: read(path.join(root, f)).split('\n').length, kind: (isRecord(f) ? 'record' : 'doc') as 'doc' | 'record' }));

  const known = new Set(files);
  const folders = new Set(files.flatMap((f) => f.split('/').slice(0, -1).map((_, i, parts) => parts.slice(0, i + 1).join('/'))));
  const baseNames = new Set(files.map((f) => path.posix.basename(f)));
  const topLevel = new Set(files.map((f) => f.split('/')[0]));
  const scripts = new Set<string>();
  for (const f of files.filter((x) => path.posix.basename(x) === 'package.json')) {
    try {
      Object.keys(readJson(path.join(root, f)).scripts ?? {}).forEach((s) => scripts.add(s));
    } catch {
      /* a broken manifest names no script */
    }
  }
  const makeTargets = new Set(files.filter((f) => path.posix.basename(f) === 'Makefile').flatMap((f) => [...read(path.join(root, f)).matchAll(/^([\w.-]+):/gm)].map((m) => m[1])));
  const docSet = new Set(docFiles.map((d) => d.path));
  const otherText = files.filter((f) => !docSet.has(f) && (isCode(f) || /\.(json|ya?ml|toml|env|sh|cfg|ini)$|(^|\/)(Dockerfile|Makefile|\.env[^/]*)$/.test(f)) && fs.statSync(path.join(root, f)).size < 1_000_000).map((f) => read(path.join(root, f))).join('\n');

  const dead: DocsScan['references']['dead'] = [];
  let checked = 0;
  const check = (file: string, line: number, ref: string, type: string, alive: boolean) => {
    checked++;
    if (!alive) dead.push({ file, line, ref, type });
  };
  for (const doc of docFiles.filter((d) => d.kind === 'doc')) {
    let fenced = false;
    read(path.join(root, doc.path)).split('\n').forEach((text, i) => {
      if (/^\s*(```|~~~)/.test(text)) return void (fenced = !fenced);
      const spans = fenced ? [text.trim()] : [...text.matchAll(/`([^`\n]+)`/g)].map((m) => m[1].trim());
      for (const span of spans) {
        const script = /\b(?:npm|pnpm|yarn|bun) run ([\w:.-]+)/.exec(span)?.[1] ?? (/\b(?:npm|pnpm|yarn) (test|start)\b/.exec(span)?.[1]);
        if (script) check(doc.path, i + 1, span, 'script', scripts.has(script));
        const target = /^make ([\w.-]+)$/.exec(span)?.[1];
        if (target && makeTargets.size) check(doc.path, i + 1, span, 'make target', makeTargets.has(target));
        if (fenced) continue;
        if (/^\$?[A-Z][A-Z0-9]*_[A-Z0-9_]+$/.test(span)) {
          check(doc.path, i + 1, span, 'env name', otherText.includes(span.replace(/^\$/, '')));
        } else if (/^[\w.@-]+(\/[\w.@-]+)*\/?$/.test(span) && (span.includes('/') || FILE_EXT.test(span))) {
          const rel = span.replace(/^\.\//, '').replace(/\/$/, '');
          const beside = path.posix.normalize(path.posix.join(path.posix.dirname(doc.path), rel));
          // A path under a folder that the repo does not have is made at run time: it is not checked.
          if (rel.includes('/') ? topLevel.has(rel.split('/')[0]) : true) {
            check(doc.path, i + 1, span, 'path', known.has(rel) || folders.has(rel) || known.has(beside) || folders.has(beside) || (!rel.includes('/') && baseNames.has(rel)));
          }
        }
      }
    });
  }
  const allDocs = docFiles.map((d) => read(path.join(root, d.path))).join('\n');
  const unitsNotNamed = docFiles.length ? units.filter((u) => u.path !== '.' && !allDocs.includes(u.path) && !allDocs.includes(path.posix.basename(u.path))).map((u) => u.path) : [];
  return {
    files: docFiles,
    records: docFiles.filter((d) => d.kind === 'record').map((d) => d.path),
    references: { checked, dead, share: checked ? Math.round((1000 * dead.length) / checked) / 10 : 0 },
    unitsNotNamed,
  };
}

interface DocCommand {
  cmd: string;
  file?: string;
  line?: number;
  url?: string;
}

/** `code-judge docs`: run the install, start and test commands that the docs judge found in the docs, in a fresh tree. */
export async function runDocCommands(out: string): Promise<string> {
  const { run, P, rubric } = loadRun(out);
  const judge = readIf<{ commands?: Record<string, DocCommand | null> }>(path.join(P.agents, 'docs-judge.yaml'));
  const commands = judge?.commands ?? {};
  const units: Unit[] = readJson(P.map).units;
  down(out); // the product of this run holds the port that the docs name
  const results: Record<string, { cmd?: string; status: 'pass' | 'fail' | 'n/a' | 'missing'; note?: string; evidence?: string }> = {};
  fs.rmSync(P.docsRun, { recursive: true, force: true });
  // A fresh tree from the Docs copy: the install of the Runs check must not help the docs.
  copyFiles(P.docsCopy, P.docsRun, walk(P.docsCopy, new Set(rubric.ignore)));
  asRepo(P.docsRun);
  const log = (name: string, text: string) => {
    const file = path.join(P.evidence, 'docs', `${name}.txt`);
    write(file, text);
    return path.relative(P.out, file);
  };

  // A doc can name a command that acts outside the tree: on a cluster, a cloud account, a registry, a remote
  // repo. The judge never runs such a command. It is `n/a`, and the scorecard says so.
  const never = (rubric.docs.never_run ?? []).map((re) => new RegExp(re, 'i'));
  const outside = (cmd: string) => never.some((re) => re.test(cmd));
  const notRun = (cmd: string) => ({ cmd, status: 'n/a' as const, note: 'not run: it acts outside this copy (a cluster, a cloud, a registry or a remote)' });

  const install = commands.install;
  if (install?.cmd && outside(install.cmd)) results.install = notRun(install.cmd);
  else if (install?.cmd) {
    const r = sh(install.cmd, { cwd: P.docsRun, timeout: rubric.timeouts.install });
    results.install = { cmd: install.cmd, status: r.code === 0 ? 'pass' : 'fail', evidence: log('install', `$ ${install.cmd}\nexit ${r.code}\n${tail(r.out + r.err)}`) };
  } else results.install = { status: 'missing', note: 'the docs give no install command' };

  const nothingToStart = units.every((u) => u.kind === 'library' || u.kind === 'infra');
  const start = commands.start;
  if (nothingToStart && !start?.cmd) results.start = { status: 'n/a', note: 'a library has nothing to start' };
  else if (start?.cmd && outside(start.cmd)) results.start = notRun(start.cmd);
  else if (start?.cmd) {
    const url = start.url ?? run.result?.start?.health;
    // Another program on the port would answer in place of the product, and the docs would pass for nothing.
    const port = portOf(url);
    if (port && (await portStaysBusy(port))) throw new JudgeError(`port ${port} is busy: free it, then run \`code-judge docs\` again`);
    const product = startProduct(start.cmd, P.docsRun, path.join(P.evidence, 'docs', 'start.log'));
    const seen = await waitForUrl(url, product, rubric.timeouts.start);
    stopProduct(product.pid);
    results.start = { cmd: start.cmd, status: seen.ok ? 'pass' : 'fail', note: seen.ok ? `${seen.url} answered` : seen.why, evidence: path.relative(P.out, product.log) };
  } else results.start = { status: 'missing', note: 'the docs give no start command' };

  const test = commands.test;
  if (test?.cmd && outside(test.cmd)) results.test = notRun(test.cmd);
  else if (test?.cmd) {
    const r = sh(test.cmd, { cwd: P.docsRun, timeout: rubric.timeouts.tests });
    results.test = { cmd: test.cmd, status: r.code === 0 ? 'pass' : 'fail', evidence: log('test', `$ ${test.cmd}\nexit ${r.code}\n${tail(r.out + r.err)}`) };
  } else results.test = units.every((u) => u.testLines === 0) ? { status: 'n/a', note: 'the project has no tests' } : { status: 'missing', note: 'the docs give no test command' };

  const scan = readJson(P.docs);
  writeJson(P.docs, { ...scan, start: results });
  fs.rmSync(P.docsRun, { recursive: true, force: true });
  return Object.entries(results).map(([name, r]) => `${name}: ${r.status}${r.cmd ? ` — ${r.cmd}` : ''}${r.note ? ` (${r.note})` : ''}`).join('\n');
}

export const hasDocs = (out: string) => exists(path.join(out, 'docs.json')) && readJson(path.join(out, 'docs.json')).files.length > 0;
