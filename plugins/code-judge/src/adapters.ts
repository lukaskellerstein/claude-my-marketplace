// What the script knows about each language: file types, test files, and the commands to install, build, lint and
// test. Version 1: TypeScript and JavaScript (node), Python, Go. Any other language gets the generic adapter.
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import type { AdapterName, Rubric } from './types.js';
import { PLUGIN, exists, q, read, readJson, round1, sh, sha, write } from './util.js';

export const EXTS: Record<AdapterName, string[]> = {
  node: ['.ts', '.tsx', '.mts', '.cts', '.js', '.jsx', '.mjs', '.cjs', '.vue', '.svelte'],
  python: ['.py'],
  go: ['.go'],
  generic: ['.rs', '.java', '.kt', '.rb', '.php', '.cs', '.c', '.cc', '.cpp', '.h', '.hpp', '.swift', '.scala', '.sh', '.lua', '.dart', '.ex', '.exs'],
};
const ALL_EXTS = new Set(Object.values(EXTS).flat());

export const isCode = (rel: string) => ALL_EXTS.has(path.extname(rel).toLowerCase()) && !rel.endsWith('.d.ts');
export const adapterOf = (rel: string): AdapterName =>
  (Object.keys(EXTS) as AdapterName[]).find((name) => EXTS[name].includes(path.extname(rel).toLowerCase())) ?? 'generic';

/** The patterns that make a file a test. The scorecard lists them. */
export const TEST_PATTERNS = ['tests/', 'test/', '__tests__/', 'e2e/', '*.test.*', '*.spec.*', 'test_*.py', '*_test.py', 'conftest.py', '*_test.go'];
export function isTest(rel: string): boolean {
  const name = path.posix.basename(rel);
  if (/(^|\/)(tests?|__tests__|e2e)\//.test(rel) || /^(playwright|vitest|jest|cypress)\.config\./.test(name)) return true;
  return /\.(test|spec)\.[^.]+$/.test(name) || /^test_.*\.py$/.test(name) || /_test\.(py|go)$/.test(name) || name === 'conftest.py';
}

// ---- pinned Node tools: one install into a cache folder, never a global install ----

let toolsRoot: string | null | undefined;
/** The folder with typescript, biome, jscpd and c8, or null when the install does not work. */
export function nodeTools(): string | null {
  if (toolsRoot !== undefined) return toolsRoot;
  const wanted = read(path.join(PLUGIN, 'configs', 'node-tools.json'));
  const cache = process.env.CODE_JUDGE_CACHE ?? path.join(os.homedir(), '.cache', 'code-judge');
  const root = path.join(cache, `node-tools-${sha(wanted).slice(0, 12)}`);
  if (!exists(path.join(root, 'node_modules', '.bin', 'biome'))) {
    write(path.join(root, 'package.json'), JSON.stringify({ name: 'code-judge-tools', private: true, dependencies: JSON.parse(wanted) }));
    const r = sh('npm install --no-audit --no-fund --loglevel=error', { cwd: root, timeout: 600 });
    if (r.code !== 0) return (toolsRoot = null);
  }
  return (toolsRoot = root);
}
export const toolBin = (name: string): string | null => {
  const root = nodeTools();
  return root ? path.join(root, 'node_modules', '.bin', name) : null;
};
export const toolVersions = (): Record<string, string> => readJson(path.join(PLUGIN, 'configs', 'node-tools.json'));

// ---- commands ----

export interface Command {
  cmd: string;
  env?: Record<string, string>;
  note?: string;
}

const pkg = (dir: string): any => (exists(path.join(dir, 'package.json')) ? readJson(path.join(dir, 'package.json')) : {});
const has = (dir: string, name: string) => exists(path.join(dir, name));
const pyEnv = (dir: string) => ({ PATH: `${path.join(dir, '.venv', 'bin')}${path.delimiter}${process.env.PATH ?? ''}`, VIRTUAL_ENV: path.join(dir, '.venv') });
const pyPrefix = (dir: string) => (has(dir, 'poetry.lock') ? 'poetry run ' : '');
/** Go keeps its build cache outside the judged tree. */
const goEnv = () => ({ GOFLAGS: '-modcacherw' });

/** The install command, and if it installs from a lockfile. `undefined`: nothing to install. */
export function installCommand(adapter: AdapterName, dir: string): (Command & { locked: boolean }) | undefined {
  if (adapter === 'node') {
    const p = pkg(dir);
    const deps = { ...p.dependencies, ...p.devDependencies, ...p.optionalDependencies };
    if (has(dir, 'package-lock.json')) return { cmd: 'npm ci --no-audit --no-fund', locked: true };
    if (has(dir, 'pnpm-lock.yaml')) return { cmd: 'pnpm install --frozen-lockfile', locked: true };
    if (has(dir, 'yarn.lock')) return { cmd: 'yarn install --frozen-lockfile', locked: true };
    if (has(dir, 'bun.lock') || has(dir, 'bun.lockb')) return { cmd: 'bun install --frozen-lockfile', locked: true };
    return Object.keys(deps).length ? { cmd: 'npm install --no-audit --no-fund', locked: false } : undefined;
  }
  if (adapter === 'python') {
    if (has(dir, 'uv.lock')) return { cmd: 'uv sync --frozen', locked: true };
    if (has(dir, 'poetry.lock')) return { cmd: 'poetry install --no-interaction', locked: true };
    if (has(dir, 'requirements.txt')) {
      const dev = ['requirements-dev.txt', 'requirements-test.txt', 'dev-requirements.txt'].filter((f) => has(dir, f)).map((f) => ` -r ${f}`).join('');
      return { cmd: `uv venv -q && uv pip install -q -r requirements.txt${dev}`, locked: true };
    }
    if (has(dir, 'pyproject.toml') || has(dir, 'setup.py')) return { cmd: 'uv venv -q && uv pip install -q -e .', locked: false };
    return undefined;
  }
  if (adapter === 'go') return has(dir, 'go.mod') ? { cmd: 'go mod download', locked: has(dir, 'go.sum') || !/^\s*require\b/m.test(read(path.join(dir, 'go.mod'))), env: goEnv() } : undefined;
  return undefined;
}

/** The neutral typecheck or build. `undefined`: this unit has nothing to build. */
export function buildCommand(adapter: AdapterName, dir: string, files: string[]): Command | undefined {
  if (adapter === 'node') {
    const typed = files.some((f) => /\.(ts|tsx|mts|cts)$/.test(f) && !f.endsWith('.d.ts'));
    if (typed) {
      const tsc = toolBin('tsc');
      if (!tsc) return { cmd: 'false', note: 'the pinned typescript did not install' };
      let config = 'tsconfig.json';
      if (!has(dir, config)) {
        config = 'tsconfig.code-judge.json';
        const neutral = read(path.join(PLUGIN, 'configs', 'tsconfig.neutral.json')).replaceAll('@@TOOLS@@', nodeTools()!);
        write(path.join(dir, config), neutral);
      }
      return { cmd: `${q(tsc)} -p ${config} --noEmit --strict`, note: has(dir, 'tsconfig.json') ? 'the tsconfig of the project, with --strict' : 'the neutral tsconfig of the plugin' };
    }
    return pkg(dir).scripts?.build ? { cmd: 'npm run build' } : undefined;
  }
  if (adapter === 'python') return { cmd: `python3 -m compileall -q -x '(^|/)(\\.venv|venv|node_modules|\\.git)/' .` };
  if (adapter === 'go') return { cmd: 'go build ./...', env: goEnv() };
  return undefined;
}

/** The neutral lint: only rules that find a mistake. It prints JSON, which `lintErrors` reads. */
export function lintCommand(adapter: AdapterName, dir: string, rubric: Rubric): Command | undefined {
  if (adapter === 'node') {
    const biome = toolBin('biome');
    return biome ? { cmd: biomeCommand(biome) } : { cmd: 'false', note: 'the pinned biome did not install' };
  }
  if (adapter === 'python') return { cmd: `uvx ruff@${rubric.tools.ruff} check --isolated --select F,E9 --output-format json .` };
  if (adapter === 'go') return { cmd: 'go vet ./...', env: goEnv() };
  return undefined;
}
export const biomeCommand = (biome: string) =>
  `${q(biome)} lint --config-path=${q(path.join(PLUGIN, 'configs', 'biome'))} --reporter=json --max-diagnostics=none --no-errors-on-unmatched --colors=off .`;

export interface Diagnostic {
  file: string;
  line: number;
  rule: string;
  message: string;
  severity: string;
}
/** The diagnostics in the JSON that biome prints. Empty when the output is not JSON. */
export function biomeDiagnostics(out: string): Diagnostic[] {
  const start = out.indexOf('{"summary"');
  if (start < 0) return [];
  try {
    const end = out.lastIndexOf('}');
    return (JSON.parse(out.slice(start, end + 1)).diagnostics ?? []).map((d: any) => ({
      file: d.location?.path ?? '',
      line: d.location?.start?.line ?? 0,
      rule: d.category ?? '',
      message: d.message ?? '',
      severity: d.severity ?? 'error',
    }));
  } catch {
    return [];
  }
}

/** The count of neutral lint errors in the output of `lintCommand`, with the first of them as text. */
export function lintErrors(adapter: AdapterName, r: { code: number; out: string; err: string }): { errors: number; sample: string[] } {
  if (adapter === 'node') {
    const errors = biomeDiagnostics(r.out).filter((d) => d.severity === 'error' || d.severity === 'fatal');
    return { errors: errors.length, sample: errors.slice(0, 10).map((d) => `${d.file}:${d.line} ${d.rule.replace('lint/', '')}: ${d.message}`) };
  }
  if (adapter === 'python') {
    try {
      const list: any[] = JSON.parse(r.out);
      return { errors: list.length, sample: list.slice(0, 10).map((d) => `${d.filename}:${d.location?.row} ${d.code}: ${d.message}`) };
    } catch {
      return { errors: r.code === 0 ? 0 : 1, sample: [r.err.trim().split('\n')[0] ?? ''] };
    }
  }
  const lines = (r.out + r.err).split('\n').filter((l) => /^\S+\.go:\d+/.test(l.trim()) || /^vet:/.test(l.trim()));
  return { errors: r.code === 0 ? 0 : Math.max(1, lines.length), sample: lines.slice(0, 10) };
}

/** The test commands of a unit, when no result file names them. */
export function testCommands(adapter: AdapterName, dir: string, files: string[]): Command[] {
  if (adapter === 'node') {
    const scripts: Record<string, string> = pkg(dir).scripts ?? {};
    const runner = has(dir, 'pnpm-lock.yaml') ? 'pnpm' : has(dir, 'yarn.lock') ? 'yarn' : 'npm';
    const names = Object.keys(scripts).filter((n) => n === 'test' || n.startsWith('test:'));
    return names.filter((n) => !/no test specified/.test(scripts[n])).map((n) => ({ cmd: n === 'test' ? `${runner} test` : `${runner} run ${n}` }));
  }
  if (adapter === 'python') return files.some(isTest) ? [{ cmd: `${pyPrefix(dir)}python -m pytest -q`, env: pyEnv(dir) }] : [];
  if (adapter === 'go') return files.some((f) => f.endsWith('_test.go')) ? [{ cmd: 'go test ./...', env: goEnv() }] : [];
  return [];
}

/** The start command of a unit, when no result file names it. */
export function startCommand(adapter: AdapterName, dir: string, files: string[]): Command | undefined {
  if (adapter === 'node') return pkg(dir).scripts?.start ? { cmd: 'npm start' } : undefined;
  if (adapter === 'go') return files.some((f) => !f.includes('/') && f.endsWith('.go') && /^package main\b/m.test(read(path.join(dir, f)))) ? { cmd: 'go run .', env: goEnv() } : undefined;
  return undefined;
}

/** A test command wrapped so that it also measures coverage. `undefined`: this adapter cannot here. */
export function coverageCommand(adapter: AdapterName, dir: string, command: Command, reportDir: string): Command | undefined {
  if (adapter === 'node') {
    const c8 = toolBin('c8');
    return c8 ? { cmd: `${q(c8)} --reporter=json-summary --reports-dir=${q(reportDir)} --temp-directory=${q(path.join(reportDir, 'tmp'))} ${command.cmd}`, env: command.env } : undefined;
  }
  if (adapter === 'python' && /python -m pytest/.test(command.cmd)) {
    const probe = sh(`${pyPrefix(dir)}python -c "import coverage"`, { cwd: dir, env: pyEnv(dir), timeout: 60 });
    if (probe.code !== 0) return undefined;
    fs.mkdirSync(reportDir, { recursive: true });
    const run = command.cmd.replace('python -m pytest', 'python -m coverage run -m pytest');
    return { cmd: `${run}; code=$?; ${pyPrefix(dir)}python -m coverage json -q -o ${q(path.join(reportDir, 'coverage.json'))}; exit $code`, env: command.env };
  }
  if (adapter === 'go' && command.cmd.startsWith('go test')) return { cmd: command.cmd.replace('go test', 'go test -cover'), env: command.env };
  return undefined;
}

/** Line coverage in percent, read from what `coverageCommand` left. */
export function readCoverage(adapter: AdapterName, reportDir: string, out: string): { lines?: number; branches?: number } | undefined {
  try {
    if (adapter === 'node') {
      const total = readJson(path.join(reportDir, 'coverage-summary.json')).total;
      return { lines: total.lines.pct, branches: total.branches.pct };
    }
    if (adapter === 'python') {
      const totals = readJson(path.join(reportDir, 'coverage.json')).totals;
      return { lines: round1(totals.percent_covered), branches: totals.num_branches ? round1((100 * totals.covered_branches) / totals.num_branches) : undefined };
    }
    if (adapter === 'go') {
      const values = [...out.matchAll(/coverage: ([\d.]+)% of statements/g)].map((m) => Number(m[1]));
      return values.length ? { lines: round1(values.reduce((a, b) => a + b, 0) / values.length) } : undefined;
    }
  } catch {
    /* no report: coverage is n/a */
  }
  return undefined;
}

/** A quick check that one changed file still builds, for the breaks. `undefined`: no check for this file. */
export function fileBuildCommand(adapter: AdapterName, dir: string, rel: string): Command | undefined {
  if (adapter === 'python') return { cmd: `python3 -m py_compile ${q(rel)}` };
  if (adapter === 'go') return { cmd: 'go build ./...', env: goEnv() };
  if (adapter === 'node') {
    if (/\.(ts|tsx|mts|cts)$/.test(rel)) return buildCommand('node', dir, [rel]);
    if (/\.(js|mjs|cjs)$/.test(rel)) return { cmd: `node --check ${q(rel)}` };
  }
  return undefined;
}
