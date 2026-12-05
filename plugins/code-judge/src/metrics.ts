// The metrics of the Code angle, for each unit: size, complexity of each function, copied code, import cycles and
// dependencies that no file uses. A tool that cannot run makes its metric `null` (n/a), never 0.
import fs from 'node:fs';
import path from 'node:path';
import { biomeCommand, biomeDiagnostics, isCode, isTest, toolBin, toolVersions } from './adapters.js';
import { dependencies, unitFiles } from './map.js';
import type { Rubric, Unit } from './types.js';
import { codeLines, exists, isText, q, read, readJson, sh, tempDir } from './util.js';

export interface Top {
  value: number;
  file: string;
  name: string;
  line: number;
}
export interface UnitMetrics {
  files: number;
  codeLines: number;
  testFiles: number;
  testLines: number;
  functions: number | null;
  maxComplexity: Top | null;
  maxLength: Top | null;
  maxNesting: Top | null;
  maxCognitive: Top | null;
  copiedShare: number | null; // percent of the lines of code that is not a test
  copies: { first: string; second: string; lines: number }[];
  importCycles: string[][] | null;
  dependencies: string[];
  unusedDependencies: string[];
  outsideTechnology: string[];
}
export interface Metrics {
  units: Record<string, UnitMetrics>;
  tools: Record<string, string>;
  na: string[]; // what did not run, and why
}

function csvLine(line: string): string[] {
  const cells: string[] = [];
  let cell = '';
  let quoted = false;
  for (let i = 0; i < line.length; i++) {
    const ch = line[i];
    if (quoted) {
      if (ch === '"' && line[i + 1] === '"') cell += line[++i];
      else if (ch === '"') quoted = false;
      else cell += ch;
    } else if (ch === '"') quoted = true;
    else if (ch === ',') {
      cells.push(cell);
      cell = '';
    } else cell += ch;
  }
  cells.push(cell);
  return cells;
}

interface Fn {
  file: string;
  name: string;
  line: number;
  ccn: number;
  length: number;
  nesting: number;
}
/** Every function that lizard finds under `root`: complexity, length, depth of nesting. */
function lizard(root: string, rubric: Rubric, na: string[]): Fn[] | null {
  const r = sh(`uvx lizard==${rubric.tools.lizard} --csv -ENS -x "*/node_modules/*" -x "*/.venv/*" .`, { cwd: root, timeout: 600 });
  const rows = r.out.split('\n').filter((l) => /^\d+,\d+,/.test(l));
  if (!rows.length && r.code !== 0 && !/^\s*$/.test(r.err)) {
    na.push(`lizard did not run: ${r.err.trim().split('\n').pop()}`);
    return null;
  }
  return rows.map((row) => {
    const c = csvLine(row);
    return { file: c[6].replace(/^\.\//, ''), name: c[7], line: Number(c[9]), ccn: Number(c[1]), length: Number(c[4]), nesting: Number(c[11] ?? 0) };
  });
}

interface Cognitive {
  file: string;
  name: string;
  line: number;
  value: number;
}
/** The cognitive complexity of the functions of one unit. `null`: no tool for this language ran. */
function cognitive(unit: Unit, dir: string, rubric: Rubric, na: string[]): Cognitive[] | null {
  if (unit.adapter === 'node') {
    const biome = toolBin('biome');
    if (!biome) return na.push('biome did not install: no cognitive complexity'), null;
    const r = sh(biomeCommand(biome), { cwd: dir, timeout: rubric.timeouts.lint });
    return biomeDiagnostics(r.out)
      .filter((d) => d.rule.endsWith('noExcessiveCognitiveComplexity'))
      .map((d) => ({ file: d.file, name: '', line: d.line, value: Number(/complexity of (\d+)/.exec(d.message)?.[1] ?? 0) }));
  }
  if (unit.adapter === 'python') {
    const report = path.join(tempDir('cj-cx-'), 'cx.json');
    const r = sh(`uvx complexipy==${rubric.tools.complexipy} . --output-format json --output ${q(report)} --isolated -q`, { cwd: dir, timeout: rubric.timeouts.lint });
    if (!exists(report)) return na.push(`complexipy did not run: ${(r.err || r.out).trim().split('\n').pop()}`), null;
    return (readJson(report) as any[]).map((f) => ({ file: f.path, name: f.function_name, line: f.line_start, value: f.complexity }));
  }
  if (unit.adapter === 'go') {
    const r = sh(`go run ${rubric.tools.gocognit} -json .`, { cwd: dir, timeout: rubric.timeouts.lint, env: { GOFLAGS: '-modcacherw' } });
    try {
      return (JSON.parse(r.out) as any[]).map((f) => ({ file: path.relative(dir, path.resolve(dir, f.Pos.Filename)), name: f.FuncName, line: f.Pos.Line, value: f.Complexity }));
    } catch {
      return na.push(`gocognit did not run: ${(r.err || r.out).trim().split('\n').pop()}`), null;
    }
  }
  return null;
}

interface Clone {
  first: string;
  second: string;
  firstStart: number;
  secondStart: number;
  lines: number;
}
/** Every block of copied code under `root`, found by jscpd. */
function copiedBlocks(root: string, na: string[]): Clone[] | null {
  const jscpd = toolBin('jscpd');
  if (!jscpd) return na.push('jscpd did not install: no copied code'), null;
  const out = tempDir('cj-jscpd-');
  const r = sh(`${q(jscpd)} --reporters json --output ${q(out)} --silent --ignore "**/node_modules/**,**/.venv/**" .`, { cwd: root, timeout: 600 });
  const report = path.join(out, 'jscpd-report.json');
  if (!exists(report)) return na.push(`jscpd did not run: ${(r.err || r.out).trim().split('\n').pop()}`), null;
  return (readJson(report).duplicates as any[]).map((d) => ({ first: d.firstFile.name, second: d.secondFile.name, firstStart: d.firstFile.start, secondStart: d.secondFile.start, lines: d.lines }));
}

/** Import cycles between the modules of a node unit: groups of files that import each other in a circle. */
export function importCycles(dir: string, files: string[]): string[][] {
  const known = new Set(files);
  const resolve = (from: string, spec: string): string | undefined => {
    const base = path.posix.normalize(path.posix.join(path.posix.dirname(from), spec));
    const swaps = [base, base.replace(/\.js$/, '.ts'), base.replace(/\.js$/, '.tsx'), base.replace(/\.mjs$/, '.mts'), base.replace(/\.jsx$/, '.tsx')];
    const adds = ['.ts', '.tsx', '.js', '.jsx', '.mjs', '.cjs', '.mts', '/index.ts', '/index.tsx', '/index.js', '/index.jsx', '/index.mjs'];
    return [...swaps, ...adds.map((a) => base + a)].find((c) => known.has(c));
  };
  const graph = new Map<string, string[]>();
  for (const file of files) {
    const text = read(path.join(dir, file)).replace(/\/\*[\s\S]*?\*\//g, '').replace(/^\s*\/\/.*$/gm, '');
    const specs = [
      ...[...text.matchAll(/^\s*(?:import|export)\s+(?!type\b)[^'"`;]*?from\s*['"]([^'"]+)['"]/gm)].map((m) => m[1]),
      ...[...text.matchAll(/^\s*import\s*['"]([^'"]+)['"]/gm)].map((m) => m[1]),
      ...[...text.matchAll(/\brequire\(\s*['"]([^'"]+)['"]\s*\)/g)].map((m) => m[1]),
    ];
    graph.set(file, [...new Set(specs.filter((s) => s.startsWith('.')).map((s) => resolve(file, s)).filter((t): t is string => !!t && t !== file))]);
  }
  // Tarjan: every strongly connected group with more than one file is a cycle.
  let counter = 0;
  const index = new Map<string, number>();
  const low = new Map<string, number>();
  const stack: string[] = [];
  const onStack = new Set<string>();
  const cycles: string[][] = [];
  const visit = (v: string) => {
    index.set(v, counter);
    low.set(v, counter++);
    stack.push(v);
    onStack.add(v);
    for (const w of graph.get(v) ?? []) {
      if (!index.has(w)) {
        visit(w);
        low.set(v, Math.min(low.get(v)!, low.get(w)!));
      } else if (onStack.has(w)) low.set(v, Math.min(low.get(v)!, index.get(w)!));
    }
    if (low.get(v) === index.get(v)) {
      const group: string[] = [];
      let w: string;
      do {
        w = stack.pop()!;
        onStack.delete(w);
        group.push(w);
      } while (w !== v);
      if (group.length > 1) cycles.push(group.sort());
    }
  };
  for (const file of files) if (!index.has(file)) visit(file);
  return cycles.sort((a, b) => a[0].localeCompare(b[0]));
}

const PY_IMPORT: Record<string, string> = { pyyaml: 'yaml', pillow: 'PIL', beautifulsoup4: 'bs4', 'scikit-learn': 'sklearn', 'python-dateutil': 'dateutil', 'opencv-python': 'cv2', 'python-dotenv': 'dotenv', pyjwt: 'jwt', 'psycopg2-binary': 'psycopg2' };

/** The direct dependencies that no file of the unit imports or names. */
function unusedDependencies(unit: Unit, dir: string, files: string[], rubric: Rubric): { direct: string[]; unused: string[] } {
  // A server, a database driver or a plugin of a framework is used with no import in the code.
  const implicit = new Set((rubric.code.used_without_import ?? []).map((d) => d.toLowerCase()));
  const direct = dependencies(unit.adapter, dir, unit.adapter !== 'node');
  if (!direct.length) return { direct, unused: [] };
  const escape = (s: string) => s.replace(/[.*+?^${}()|[\]\\/]/g, '\\$&');
  const texts = files
    .filter((f) => !/(^|\/)(package(-lock)?\.json|pnpm-lock\.yaml|yarn\.lock|go\.(mod|sum)|uv\.lock|poetry\.lock|requirements[^/]*\.txt|pyproject\.toml)$/.test(f))
    .filter((f) => isText(path.join(dir, f)) && fs.statSync(path.join(dir, f)).size < 1_000_000)
    .map((f) => read(path.join(dir, f)));
  // The scripts of package.json can name a dependency too (a command line tool).
  if (unit.adapter === 'node') texts.push(JSON.stringify(readJson(path.join(dir, 'package.json')).scripts ?? {}));
  const unused = direct.filter((dep) => {
    if (implicit.has(dep.toLowerCase())) return false;
    const names = unit.adapter === 'python' ? [dep, dep.replace(/-/g, '_'), PY_IMPORT[dep] ?? dep] : [dep];
    const pattern = new RegExp(names.map((n) => `(^|[^\\w@/.-])${escape(n)}([^\\w-]|$)`).join('|'), 'm');
    return !texts.some((t) => pattern.test(t));
  });
  return { direct, unused };
}

const top = <T extends { file: string; name: string; line: number }>(list: T[], value: (item: T) => number): Top | null => {
  const best = [...list].sort((a, b) => value(b) - value(a))[0];
  return best ? { value: value(best), file: best.file, name: best.name, line: best.line } : null;
};

/** Measure every unit of the clean copy. Run before the install: the tree holds no dependency folder yet. */
export function measure(root: string, files: string[], units: Unit[], rubric: Rubric): Metrics {
  const na: string[] = [];
  const fns = lizard(root, rubric, na);
  const clones = copiedBlocks(root, na);
  const result: Metrics = { units: {}, tools: { lizard: rubric.tools.lizard, ...toolVersions() }, na };
  for (const unit of units) {
    const dir = path.join(root, unit.path);
    const own = unitFiles(unit, units, files);
    const code = own.filter((f) => isCode(f) && !isTest(f));
    const tests = own.filter((f) => isCode(f) && isTest(f));
    const inUnit = (file: string) => (unit.path === '.' ? file : file.startsWith(`${unit.path}/`) ? file.slice(unit.path.length + 1) : null);
    const mine = (fns ?? []).map((f) => ({ ...f, file: inUnit(f.file) ?? '' })).filter((f) => code.includes(f.file));
    const cog = code.length ? cognitive(unit, dir, rubric, na)?.filter((c) => code.includes(c.file)) ?? null : null;
    // Copied lines: the second place of each copy, counted one time for each line.
    let copiedShare: number | null = null;
    const copies: UnitMetrics['copies'] = [];
    if (clones) {
      const copied = new Set<string>();
      for (const c of clones) {
        const second = inUnit(c.second);
        const first = inUnit(c.first);
        if (!second || !code.includes(second) || (first !== null && !code.includes(first) && isTest(first))) continue;
        for (let i = 0; i < c.lines; i++) copied.add(`${second}:${c.secondStart + i}`);
        copies.push({ first: `${c.first}:${c.firstStart}`, second: `${c.second}:${c.secondStart}`, lines: c.lines });
      }
      const all = code.reduce((sum, f) => sum + read(path.join(dir, f)).split('\n').length, 0);
      copiedShare = all ? Math.round((1000 * copied.size) / all) / 10 : 0;
    }
    const deps = unusedDependencies(unit, dir, own, rubric);
    result.units[unit.path] = {
      files: code.length,
      codeLines: code.reduce((sum, f) => sum + codeLines(read(path.join(dir, f))), 0),
      testFiles: tests.length,
      testLines: tests.reduce((sum, f) => sum + codeLines(read(path.join(dir, f))), 0),
      functions: fns ? mine.length : null,
      maxComplexity: fns ? top(mine, (f) => f.ccn) : null,
      maxLength: fns ? top(mine, (f) => f.length) : null,
      maxNesting: fns ? top(mine, (f) => f.nesting) : null,
      maxCognitive: cog ? top(cog, (c) => c.value) ?? { value: 0, file: '', name: '', line: 0 } : null,
      copiedShare,
      copies: copies.slice(0, 20),
      importCycles: unit.adapter === 'node' ? importCycles(dir, code) : unit.adapter === 'go' ? [] : null,
      dependencies: deps.direct,
      unusedDependencies: deps.unused,
      outsideTechnology: [],
    };
  }
  return result;
}
