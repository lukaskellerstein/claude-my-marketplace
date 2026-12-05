// Works · Runs: install, start, typecheck or build, lint, own tests, in the clean copy. Also what needs the installed
// tree: the second test run (stable, coverage), the times, and the two scanners of Works · Defects.
import { spawn } from 'node:child_process';
import fs from 'node:fs';
import net from 'node:net';
import path from 'node:path';
import { type Command, buildCommand, isTest, coverageCommand, installCommand, lintCommand, lintErrors, readCoverage, startCommand, testCommands } from './adapters.js';
import { unitFiles } from './map.js';
import { type Paths, type Rubric, type Run, type Unit, loadRun } from './types.js';
import { JudgeError, die, exists, median, q, read, readJson, round1, sh, slug, tail, walk, write, writeJson } from './util.js';

export interface Check {
  status: 'pass' | 'fail' | 'n/a';
  note: string;
  evidence?: string;
}
export interface Product {
  pid: number;
  log: string;
  /** Set when the process ended by itself: its exit code, or `null` when a signal ended it. */
  ended?: { code: number | null };
}

// ---- a product that runs in the background ----

export function startProduct(cmd: string, cwd: string, log: string, env?: Record<string, string>): Product {
  fs.mkdirSync(path.dirname(log), { recursive: true });
  const fd = fs.openSync(log, 'w');
  const child = spawn(cmd, { cwd, shell: true, detached: true, stdio: ['ignore', fd, fd], env: { ...process.env, NO_COLOR: '1', ...env } });
  const product: Product = { pid: child.pid ?? 0, log };
  child.once('exit', (code) => (product.ended = { code }));
  child.unref();
  fs.closeSync(fd);
  return product;
}
const alive = (pid: number) => {
  try {
    process.kill(pid, 0);
    return true;
  } catch {
    return false;
  }
};
/** Stop the product and everything it started: the whole process group. */
export function stopProduct(pid: number): void {
  for (const signal of ['SIGTERM', 'SIGKILL'] as const) {
    try {
      process.kill(-pid, signal);
    } catch {
      return;
    }
    sh('sleep 0.5');
  }
}
const sleep = (ms: number) => new Promise((resolve) => setTimeout(resolve, ms));

/** Wait until the product answers. With no address given, take the first local URL that the process prints. */
export async function waitForUrl(url: string | undefined, product: Product, seconds: number): Promise<{ ok: boolean; url?: string; why?: string; ms: number }> {
  const started = Date.now();
  while (Date.now() - started < seconds * 1000) {
    const printed = exists(product.log) ? read(product.log) : '';
    const target = url ?? /https?:\/\/(localhost|127\.0\.0\.1|0\.0\.0\.0|\[::1?\])(:\d+)?[^\s'"<>)]*/.exec(printed)?.[0].replace('0.0.0.0', 'localhost').replace(/\[::1?\]/, 'localhost');
    if (target) {
      try {
        const response = await fetch(target, { signal: AbortSignal.timeout(3000), redirect: 'manual' });
        if (response.status < 500) return { ok: true, url: target, ms: Date.now() - started };
      } catch {
        /* not up yet */
      }
    }
    if (!alive(product.pid)) return { ok: false, url: target, why: `the process stopped: ${tail(printed, 3).replace(/\n/g, ' | ') || 'no output'}`, ms: Date.now() - started };
    await sleep(300);
  }
  return { ok: false, url, why: url ? `no answer from ${url} in ${seconds} seconds` : `the process printed no address in ${seconds} seconds`, ms: Date.now() - started };
}

export const portOf = (url?: string) => {
  try {
    const u = new URL(url!);
    return Number(u.port || (u.protocol === 'https:' ? 443 : 80));
  } catch {
    return undefined;
  }
};
export const portBusy = (port: number) =>
  new Promise<boolean>((resolve) => {
    const socket = net.connect({ port, host: 'localhost' });
    socket.setTimeout(1000);
    socket.once('connect', () => (socket.destroy(), resolve(true)));
    socket.once('timeout', () => (socket.destroy(), resolve(false)));
    socket.once('error', () => resolve(false));
  });
/** A port that a product just let go of can stay busy for some seconds (a container engine's port forwarder). Wait up to `seconds` before calling it busy. */
export async function portStaysBusy(port: number, seconds = 60): Promise<boolean> {
  const until = Date.now() + seconds * 1000;
  while (await portBusy(port)) {
    if (Date.now() > until) return true;
    await new Promise((resolve) => setTimeout(resolve, 2000));
  }
  return false;
}

/** How the product starts: the result file first, then the first unit that has a start command. */
export function startOf(run: Run, P: Paths, units: Unit[]): { cmd: string; cwd: string; env?: Record<string, string>; health?: string } | undefined {
  if (run.result?.start?.run) return { cmd: run.result.start.run, cwd: P.clean, health: run.result.start.health };
  const files = walk(P.clean, new Set(['node_modules', '.git', '.venv']));
  for (const unit of units) {
    const dir = path.join(P.clean, unit.path);
    const command = startCommand(unit.adapter, dir, unitFiles(unit, units, files));
    if (command) return { cmd: command.cmd, cwd: dir, env: command.env, health: run.result?.start?.health };
  }
  return undefined;
}

/** `code-judge up`: start the product and leave it running, for the testers and the reproducer. */
export async function up(out: string): Promise<string> {
  const { run, P, rubric } = loadRun(out);
  const start = startOf(run, P, readJson(P.map).units);
  if (!start) die('this project has no start command: give one in a result file');
  // A second `up` is no error: the product of this run already runs.
  if (exists(P.pid)) {
    const running = readJson(P.pid);
    if (alive(running.pid)) return `the product already runs at ${running.url}`;
    fs.rmSync(P.pid);
  }
  const port = portOf(start.health);
  if (port && (await portStaysBusy(port))) die(`port ${port} is busy: free it, then run again`);
  const product = startProduct(start.cmd, start.cwd, path.join(P.evidence, 'product.log'), start.env);
  const seen = await waitForUrl(start.health, product, rubric.timeouts.start);
  if (!seen.ok) {
    stopProduct(product.pid);
    die(`the product did not start: ${seen.why}`);
  }
  writeJson(P.pid, { pid: product.pid, url: seen.url, log: product.log });
  return `the product runs at ${seen.url} (stop it with \`code-judge down\`)`;
}
export function down(out: string): string {
  const { P } = loadRun(out);
  if (!exists(P.pid)) return 'no product runs';
  stopProduct(readJson(P.pid).pid);
  fs.rmSync(P.pid);
  return 'the product is stopped';
}

// ---- the container engine, also for Ship ----

let engine: string | null | undefined;
export function containerEngine(): string | null {
  if (engine !== undefined) return engine;
  if (process.env.CODE_JUDGE_NO_ENGINE) return (engine = null);
  for (const name of ['docker', 'podman']) if (sh(`${name} info`, { timeout: 20 }).code === 0) return (engine = name);
  return (engine = null);
}

// ---- the scanners of Works · Defects ----

function scanners(P: Paths, units: Unit[], rubric: Rubric) {
  const audit: { status: 'ok' | 'holes' | 'n/a'; holes: string[]; note: string } = { status: 'n/a', holes: [], note: '' };
  const notes: string[] = [];
  let ran = false;
  for (const unit of units) {
    const dir = path.join(P.clean, unit.path);
    if (unit.adapter === 'node' && exists(path.join(dir, 'package-lock.json'))) {
      const r = sh('npm audit --omit=dev --json', { cwd: dir, timeout: 120 });
      try {
        const found = Object.values<any>(JSON.parse(r.out).vulnerabilities ?? {}).filter((v) => v.severity === 'high' || v.severity === 'critical');
        audit.holes.push(...found.map((v) => `${v.name} (${v.severity})`));
        ran = true;
      } catch {
        notes.push(`npm audit did not run in ${unit.path}`);
      }
    } else if (unit.adapter === 'python' && (exists(path.join(dir, 'requirements.txt')) || exists(path.join(dir, 'uv.lock')))) {
      // A uv project has no requirements file: uv writes one from its lockfile, with the pinned versions.
      let requirements = 'requirements.txt';
      if (!exists(path.join(dir, requirements))) {
        requirements = path.join(P.evidence, 'runs', `requirements-${slug(unit.path)}.txt`);
        fs.mkdirSync(path.dirname(requirements), { recursive: true });
        sh(`uv export --frozen --no-dev --no-emit-project --no-hashes -q -o ${q(requirements)}`, { cwd: dir, timeout: 120 });
      }
      const r = sh(`uvx pip-audit@${rubric.tools.pip_audit} -r ${q(requirements)} --no-deps --disable-pip -f json --progress-spinner off`, { cwd: dir, timeout: 300 });
      try {
        const found = (JSON.parse(r.out).dependencies as any[]).filter((d) => d.vulns?.length);
        audit.holes.push(...found.map((d) => `${d.name} ${d.version} (${d.vulns.length} known)`));
        ran = true;
        if (!notes.includes('pip-audit gives no level: every known hole counts')) notes.push('pip-audit gives no level: every known hole counts');
      } catch {
        notes.push(`pip-audit did not run in ${unit.path}`);
      }
    } else if (unit.adapter === 'go' && exists(path.join(dir, 'go.mod'))) {
      const r = sh(`go run ${rubric.tools.govulncheck} -format json ./...`, { cwd: dir, timeout: 600, env: { GOFLAGS: '-modcacherw' } });
      if (r.code === 0 || r.out.includes('"finding"')) {
        // Only a hole that the code calls counts: the finding names a function in its trace.
        const called = new Set([...r.out.matchAll(/"osv":\s*"([^"]+)"[\s\S]*?"function":/g)].map((m) => m[1]));
        audit.holes.push(...[...called].map((id) => `${id} (called)`));
        ran = true;
      } else notes.push(`govulncheck did not run in ${unit.path}`);
    }
  }
  audit.status = ran ? (audit.holes.length ? 'holes' : 'ok') : 'n/a';
  audit.note = notes.join('; ') || (ran ? '' : 'no lockfile that a scanner reads');

  const secrets: { status: 'ok' | 'found' | 'n/a'; findings: string[]; note: string } = { status: 'n/a', findings: [], note: '' };
  const tool = containerEngine();
  if (!tool) secrets.note = 'no container engine runs: gitleaks is n/a';
  else {
    const report = path.join(P.evidence, 'gitleaks.json');
    write(report, '[]');
    const mount = `-v ${q(P.docsCopy)}:/repo:ro -v ${q(path.dirname(report))}:/out`;
    const base = `${tool} run --rm ${mount} ${rubric.tools.gitleaks_image}`;
    let r = sh(`${base} dir /repo --no-banner --exit-code 0 --report-format json --report-path /out/gitleaks.json`, { timeout: 300 });
    if (r.code !== 0) r = sh(`${base} detect --no-git --source /repo --no-banner --exit-code 0 --report-format json --report-path /out/gitleaks.json`, { timeout: 300 });
    if (r.code !== 0) secrets.note = `gitleaks did not run: ${tail(r.err || r.out, 1)}`;
    else {
      const found = ((readJson(report) ?? []) as any[]).map((f) => ({ file: String(f.File).replace(/^\/repo\//, ''), line: f.StartLine, rule: f.RuleID }));
      // A key in a test file is test data: it does not count, and the scorecard names how many there are.
      const real = found.filter((f) => !isTest(f.file));
      secrets.findings = real.map((f) => `${f.file}:${f.line} ${f.rule}`);
      secrets.status = real.length ? 'found' : 'ok';
      if (found.length > real.length) secrets.note = `${found.length - real.length} in test files do not count`;
    }
  }
  return { audit, secrets };
}

// ---- the five checks ----

function testCount(out: string): number {
  const node = [...out.matchAll(/^(?:#|ℹ) tests (\d+)/gm)].reduce((sum, m) => sum + Number(m[1]), 0);
  const passed = [...out.matchAll(/\b(\d+) passed\b/g)].reduce((sum, m) => sum + Number(m[1]), 0);
  const go = [...out.matchAll(/^ok\s+\S+/gm)].length;
  return node || passed || go;
}

/**
 * How many tests failed, read from the output of the common test runners. `null`: the output names no count.
 * With it, a test command that is red on the code as it is can still show a break: more tests fail.
 */
export function failedCount(out: string): number | null {
  const sum = (re: RegExp) => [...out.matchAll(re)].reduce((n, m) => n + Number(m[1]), 0);
  const counts = sum(/\b(\d+) (?:failed|failing|errors?)\b/gi) + sum(/^(?:#|ℹ) fail (\d+)/gm) + [...out.matchAll(/^--- FAIL:/gm)].length;
  if (counts) return counts;
  return /\b\d+ (passed|passing)\b|^(?:#|ℹ) pass \d+|^ok\s+\S+/m.test(out) ? 0 : null;
}

export async function runs(out: string, sandboxed: boolean): Promise<string> {
  const { run, P, rubric } = loadRun(out);
  const units: Unit[] = readJson(P.map).units;
  const files = walk(P.clean, new Set(rubric.ignore));
  const ran: string[] = [];
  const log = (name: string, text: string) => {
    const file = path.join(P.evidence, 'runs', `${name}.txt`);
    write(file, text);
    return path.relative(P.out, file);
  };
  const exec = (name: string, command: Command, cwd: string, timeout: number) => {
    ran.push(`${path.relative(P.clean, cwd) || '.'}$ ${command.cmd}`);
    const r = sh(command.cmd, { cwd, timeout, env: command.env });
    return { ...r, evidence: log(name, `$ ${command.cmd}\nexit ${r.code}${r.timedOut ? ' (timed out)' : ''}\n${tail(r.out + r.err, 80)}`) };
  };
  const dirOf = (u: Unit) => path.join(P.clean, u.path);
  const own = (u: Unit) => unitFiles(u, units, files);
  const checks: Record<string, Check> = {};

  // The start is checked first for its port: a busy port stops the score, and no file is written.
  const start = startOf(run, P, units);
  const port = portOf(start?.health);
  if (port && (await portStaysBusy(port))) throw new JudgeError(`port ${port} is busy: free it, then run \`code-judge runs\` again. No scorecard is written.`);

  // Install
  const installStarted = Date.now();
  const installs = run.result?.start?.install
    ? [{ unit: '.', dir: P.clean, command: { cmd: run.result.start.install, locked: true } }]
    : units.map((u) => ({ unit: u.path, dir: dirOf(u), command: installCommand(u.adapter, dirOf(u)) })).filter((i) => i.command);
  if (!installs.length) checks.install = { status: 'n/a', note: 'nothing to install' };
  else {
    const done = installs.map((i) => ({ ...i, r: exec(`install-${slug(i.unit)}`, i.command!, i.dir, rubric.timeouts.install) }));
    const failed = done.filter((d) => d.r.code !== 0);
    const unlocked = done.filter((d) => !d.command!.locked);
    checks.install = failed.length
      ? { status: 'fail', note: `\`${failed[0].command!.cmd}\` exits ${failed[0].r.code} in ${failed[0].unit}`, evidence: failed[0].r.evidence }
      : unlocked.length
        ? { status: 'fail', note: `${unlocked[0].unit} has no lockfile: the install is not repeatable`, evidence: unlocked[0].r.evidence }
        : { status: 'pass', note: done.map((d) => d.command!.cmd).join(', '), evidence: done[0].r.evidence };
  }
  const installSeconds = round1((Date.now() - installStarted) / 1000);

  // Typecheck or build
  const builds = units.map((u) => ({ unit: u, command: buildCommand(u.adapter, dirOf(u), own(u)) })).filter((b) => b.command);
  if (!builds.length) checks.build = { status: 'n/a', note: 'nothing to typecheck or build' };
  else {
    const done = builds.map((b) => ({ ...b, r: exec(`build-${slug(b.unit.path)}`, b.command!, dirOf(b.unit), rubric.timeouts.build) }));
    const failed = done.find((d) => d.r.code !== 0);
    checks.build = failed
      ? { status: 'fail', note: `${failed.command!.note ?? failed.command!.cmd}: exit ${failed.r.code} in ${failed.unit.path}`, evidence: failed.r.evidence }
      : { status: 'pass', note: done.map((d) => d.command!.note ?? d.command!.cmd).join(', '), evidence: done[0].r.evidence };
  }

  // Lint, with the neutral config of the plugin. The project's own lint is shown, and it does not count.
  const lints = units.map((u) => ({ unit: u, command: lintCommand(u.adapter, dirOf(u), rubric) })).filter((l) => l.command);
  if (!lints.length) checks.lint = { status: 'n/a', note: 'no neutral lint for this language' };
  else {
    const done = lints.map((l) => {
      const r = exec(`lint-${slug(l.unit.path)}`, l.command!, dirOf(l.unit), rubric.timeouts.lint);
      return { ...l, r, found: lintErrors(l.unit.adapter, r) };
    });
    const errors = done.reduce((sum, d) => sum + d.found.errors, 0);
    const sample = done.flatMap((d) => d.found.sample).slice(0, 10);
    checks.lint = errors
      ? { status: 'fail', note: `${errors} errors under the neutral config`, evidence: log('lint-errors', sample.join('\n')) }
      : { status: 'pass', note: '0 errors under the neutral config' };
  }

  // Own tests: every test command exits 0, and at least one test ran.
  const where = (t: { dir: string; command: Command }) => (t.dir === P.clean ? t.command.cmd : `${path.relative(P.clean, t.dir)}: ${t.command.cmd}`);
  const tests: { unit: Unit | null; dir: string; command: Command }[] = run.result?.checks?.test
    ? run.result.checks.test.map((cmd) => ({ unit: null, dir: P.clean, command: { cmd } }))
    : units.flatMap((u) => testCommands(u.adapter, dirOf(u), own(u)).map((command) => ({ unit: u, dir: dirOf(u), command })));
  const first = tests.map((t, i) => ({ ...t, r: exec(`tests-${i + 1}`, t.command, t.dir, rubric.timeouts.tests) }));
  const count = first.reduce((sum, t) => sum + testCount(t.r.out + t.r.err), 0);
  if (!tests.length) checks.tests = { status: 'fail', note: 'the project has no test command' };
  else {
    const failed = first.find((t) => t.r.code !== 0);
    checks.tests = failed
      ? { status: 'fail', note: `\`${where(failed)}\` exits ${failed.r.code}: ${tail(failed.r.out + failed.r.err, 1).trim().slice(-160) || 'no output'}`, evidence: failed.r.evidence }
      : { status: 'pass', note: `${tests.map((t) => t.command.cmd).join(', ')} — ${count || 'some'} tests`, evidence: first[0].r.evidence };
  }

  // The second run of the tests: a result that changes is a flaky test. It also measures the coverage.
  const coverage: { cmd: string; lines?: number; branches?: number }[] = [];
  const second = first.map((t, i) => {
    const reportDir = path.join(P.evidence, 'coverage', String(i + 1));
    const wrapped = t.unit ? coverageCommand(t.unit.adapter, t.dir, t.command, reportDir) : coverageCommand(units[0].adapter, t.dir, t.command, reportDir);
    let r = exec(`tests-${i + 1}-again`, wrapped ?? t.command, t.dir, rubric.timeouts.tests);
    const read = wrapped ? readCoverage((t.unit ?? units[0]).adapter, reportDir, r.out + r.err) : undefined;
    if (read) coverage.push({ cmd: where(t), ...read });
    // The raw data of the coverage tool is large (70 MB for a small project), and only the summary is evidence.
    fs.rmSync(path.join(reportDir, 'tmp'), { recursive: true, force: true });
    // The coverage tool can be the cause of another result. Then the plain command decides.
    if (wrapped && (r.code === 0) !== (t.r.code === 0)) r = exec(`tests-${i + 1}-plain-again`, t.command, t.dir, rubric.timeouts.tests);
    return { cmd: where(t), first: t.r.code === 0, second: r.code === 0 };
  });
  const flaky = second.filter((s) => s.first !== s.second).map((s) => s.cmd);

  // Start: the product answers its health address. A failed start runs one more time.
  let perf: Record<string, number | undefined> = { installSeconds, tests: count || undefined };
  let invalid: string | undefined;
  if (!start) checks.start = { status: 'n/a', note: units.some((u) => u.kind === 'api' || u.kind === 'ui' || u.kind === 'service') ? 'the script found no start command (a result file can give one)' : 'nothing to start' };
  else {
    let last: Awaited<ReturnType<typeof waitForUrl>> | undefined;
    let product: Product | undefined;
    for (let attempt = 1; attempt <= 2; attempt++) {
      ran.push(`${path.relative(P.clean, start.cwd) || '.'}$ ${start.cmd}`);
      product = startProduct(start.cmd, start.cwd, path.join(P.evidence, 'runs', `start-${attempt}.log`), start.env);
      last = await waitForUrl(start.health, product, rubric.timeouts.start);
      if (last.ok) break;
      stopProduct(product.pid);
    }
    const evidence = path.relative(P.out, product!.log);
    if (last!.ok) {
      const times: number[] = [];
      for (let i = 0; i < 20; i++) {
        const t = performance.now();
        try {
          await (await fetch(last!.url!, { signal: AbortSignal.timeout(10000) })).arrayBuffer();
          times.push(performance.now() - t);
        } catch {
          /* a call that fails gives no time */
        }
      }
      const rss = sh('ps -axo pgid=,rss=').out.split('\n').map((l) => l.trim().split(/\s+/).map(Number)).filter(([pgid]) => pgid === product!.pid).reduce((sum, [, kb]) => sum + (kb || 0), 0);
      perf = { ...perf, startSeconds: round1(last!.ms / 1000), responseMs: times.length ? round1(median(times)) : undefined, memoryMb: rss ? round1(rss / 1024) : undefined };
      stopProduct(product!.pid);
      checks.start = { status: 'pass', note: `${last!.url} answered in ${round1(last!.ms / 1000)} s`, evidence };
    } else if (!start.health && !last!.url && alive(product!.pid)) {
      stopProduct(product!.pid);
      checks.start = { status: 'n/a', note: 'the process printed no address in 60 seconds', evidence };
    } else if (!start.health && !last!.url && product!.ended?.code === 0) {
      // A program that does its job and ends with exit 0 is a command-line tool, not a server that failed.
      checks.start = { status: 'n/a', note: 'the program ran and ended with exit 0: it is no server', evidence };
    } else {
      stopProduct(product!.pid);
      checks.start = { status: 'fail', note: `two starts failed: ${last!.why}`, evidence };
      if (sandboxed) invalid = 'the product did not start, and the script ran inside the sandbox: the machine can be the cause';
    }
  }

  // Two units can have the same test command, so the folder is part of the name.
  const testResults = first.map((t) => ({ cmd: t.command.cmd, cwd: path.relative(P.clean, t.dir) || '.', pass: t.r.code === 0, code: t.r.code, failed: failedCount(t.r.out + t.r.err) }));
  writeJson(P.runs, { checks, perf, flaky, coverage, testCommands: testResults, scanners: scanners(P, units, rubric), sandboxed, invalid, ran });
  return [
    ...['install', 'start', 'build', 'lint', 'tests'].map((name) => `${name}: ${checks[name].status} — ${checks[name].note}`),
    flaky.length ? `flaky: ${flaky.join(', ')}` : 'stable: the second test run gave the same result',
    ...(invalid ? [`INVALID: ${invalid}`] : []),
  ].join('\n');
}
