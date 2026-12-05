// Test helpers: call the bundled script, copy a fixture to a temp folder, and write the files that agents write.
import { spawnSync } from 'node:child_process';
import { cpSync, mkdirSync, mkdtempSync, readFileSync, realpathSync, writeFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';

export const PLUGIN = dirname(dirname(fileURLToPath(import.meta.url)));
export const CJ = join(PLUGIN, 'scripts', 'code-judge.mjs');
export const FIXTURES = join(PLUGIN, 'tests', 'fixtures');

export const tempDir = (prefix) => realpathSync(mkdtempSync(join(tmpdir(), prefix)));

/** Run the script. Never a container engine in a test: the checks that need one are n/a. */
export function cj(args, opts = {}) {
  // Inside `node --test`, NODE_TEST_CONTEXT makes a nested `node --test` run nothing. The project's tests must run.
  const { NODE_TEST_CONTEXT: _nested, ...env } = process.env;
  const r = spawnSync(process.execPath, [CJ, ...args], { encoding: 'utf8', cwd: opts.cwd, env: { ...env, CODE_JUDGE_NO_ENGINE: '1', ...opts.env } });
  return { code: r.status, out: r.stdout ?? '', err: r.stderr ?? '' };
}

/** A copy of a fixture in a temp folder, so a test can change it. */
export function fixtureCopy(name) {
  const dir = tempDir(`cj-${name}-`);
  cpSync(join(FIXTURES, name), dir, { recursive: true });
  return dir;
}

/** `prepare` on a fixture. Returns the run folder. */
export function prepared(source, extra = []) {
  const out = join(tempDir('cj-run-'), 'run');
  const r = cj(['prepare', source, '--out', out, '--model', 'test-model', ...extra]);
  if (r.code !== 0) throw new Error(`prepare failed: ${r.err}`);
  return out;
}

export const json = (file) => JSON.parse(readFileSync(file, 'utf8'));
export function put(file, value) {
  mkdirSync(dirname(file), { recursive: true });
  writeFileSync(file, typeof value === 'string' ? value : JSON.stringify(value, null, 2));
}

/** The tools that measure can be missing on a machine with no network: a test of their numbers then skips. */
export const toolsRan = (metrics) => metrics.na.length === 0;

const five = (levels, reason) => Object.fromEntries(['clean', 'solid', 'easy_to_read', 'simple', 'technologies'].map((c) => [c, { level: levels[c] ?? 5, reasons: (levels[c] ?? 5) < 5 ? [reason] : [] }]));
/** Write the file of one judge run. */
export const judge = (out, run, levels, reason = { file: 'src/c.ts', line: 1, why: 'a copy' }) => put(join(out, 'agents', `judge-root-${run}.yaml`), { unit: '.', levels: five(levels, reason) });
