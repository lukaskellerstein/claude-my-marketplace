// The Tests angle: do the project's tests notice when the code breaks? The script picks the places with a fixed
// seed, an agent writes one small break for each place, and the script applies each break alone and runs the tests.
import fs from 'node:fs';
import path from 'node:path';
import { type Command, fileBuildCommand, isCode, isTest, testCommands } from './adapters.js';
import { unitFiles, unitOf } from './map.js';
import { down, failedCount } from './runs.js';
import { type Rubric, type Unit, loadRun } from './types.js';
import { q, read, readIf, readJson, sh, sha, tail, walk, write, writeJson } from './util.js';

export interface Place {
  id: string;
  unit: string;
  file: string; // from the root of the tree
  line: number;
  text: string;
}

/** A line where a small break is possible: a condition, a limit, a constant, a call or a return. */
function breakable(raw: string): boolean {
  const line = raw.trim();
  if (line.length < 6 || /^(\/\/|#|\*|\/\*|import\b|from\b|export\s+(type|interface|\*|\{)|type\b|interface\b|package\b|use\b|@|\}|\{|\)|\]|"""|''')/.test(line)) return false;
  if (/^[)\]};,]*$/.test(line)) return false;
  return /\b(if|elif|while|return|case|unless)\b/.test(line) || /[<>]=?\s*[\w(]|[!=]==?|&&|\|\||\band\b|\bor\b|\bnot\b/.test(line) || /(^|[^\w.])\d+(\.\d+)?\b/.test(line) || /^(await\s+)?[\w.$]+\([^)]*\)\s*;?$/.test(line);
}

/**
 * Pick the places by a hash of the seed, the file path and the text of the line. The same tree gives the same places
 * in every run, and a change in one file does not move the picks in the others.
 */
export function pickPlaces(root: string, files: string[], units: Unit[], rubric: Rubric): { seed: string; places: Place[]; spare: Place[] } {
  const all: (Place & { key: string })[] = [];
  for (const unit of units) {
    for (const rel of unitFiles(unit, units, files).filter((f) => isCode(f) && !isTest(f))) {
      const file = unit.path === '.' ? rel : `${unit.path}/${rel}`;
      const seen = new Map<string, number>();
      // A line inside a docstring or a block comment is text, not code: a change there breaks nothing.
      let inText: string | undefined;
      read(path.join(root, file)).split('\n').forEach((text, i) => {
        if (inText) {
          if (text.includes(inText)) inText = undefined;
          return;
        }
        const quote = /^\s*[rRbBuUfF]{0,2}("""|''')/.exec(text)?.[1];
        const opens = quote ?? (/^\s*\/\*/.test(text) ? '*/' : undefined);
        if (opens) {
          // It also ends on this line when its end mark comes after the start.
          const after = text.slice(text.indexOf(quote ?? '/*') + (quote ? 3 : 2));
          if (!after.includes(opens)) inText = opens;
          return;
        }
        if (!breakable(text)) return;
        const nth = (seen.get(text.trim()) ?? 0) + 1;
        seen.set(text.trim(), nth);
        all.push({ id: '', unit: unit.path, file, line: i + 1, text, key: sha(`${rubric.tests.seed}\0${file}\0${text.trim()}\0${nth}`) });
      });
    }
  }
  all.sort((a, b) => a.key.localeCompare(b.key));
  // The primary places are spread over the units by their share of the code (largest remainder).
  const want = Math.min(rubric.tests.breaks, all.length);
  const quota = units.map((u) => ({ unit: u.path, exact: u.share * want, have: all.filter((p) => p.unit === u.path).length }));
  const take = new Map(quota.map((x) => [x.unit, Math.min(Math.floor(x.exact), x.have)]));
  let left = want - [...take.values()].reduce((a, b) => a + b, 0);
  for (const x of [...quota].sort((a, b) => (b.exact % 1) - (a.exact % 1) || b.have - a.have)) {
    while (left > 0 && take.get(x.unit)! < x.have && (take.get(x.unit)! < Math.ceil(x.exact) || quota.every((y) => take.get(y.unit)! >= Math.min(Math.ceil(y.exact), y.have)))) {
      take.set(x.unit, take.get(x.unit)! + 1);
      left--;
    }
  }
  const primary = all.filter((p) => {
    const n = take.get(p.unit) ?? 0;
    if (n > 0) take.set(p.unit, n - 1);
    return n > 0;
  });
  const spare = all.filter((p) => !primary.includes(p)).slice(0, rubric.tests.spare);
  const strip = (list: (Place & { key: string })[], prefix: string) => list.map(({ key: _key, ...p }, i) => ({ ...p, id: `${prefix}${String(i + 1).padStart(2, '0')}` }));
  return { seed: rubric.tests.seed, places: strip(primary, 'B'), spare: strip(spare, 'S') };
}

/** "Kept up to date": the share of the commits that change code and also change a test. `null` under the limit. */
export function testUpkeep(source: string, ref: string | undefined, rubric: Rubric): { commits: number; withTests: number; share: number | null } {
  const r = sh(`git log ${ref ? q(ref) : ''} --no-merges --name-only --pretty=format:%x00`, { cwd: source, timeout: 120 });
  if (r.code !== 0) return { commits: 0, withTests: 0, share: null };
  const commits = r.out.split('\0').map((c) => c.split('\n').filter(Boolean)).filter((names) => names.some((f) => isCode(f) && !isTest(f)));
  const withTests = commits.filter((names) => names.some((f) => isCode(f) && isTest(f))).length;
  return { commits: commits.length, withTests, share: commits.length >= rubric.tests.history_min_commits ? Math.round((100 * withTests) / commits.length) : null };
}

interface Break {
  id: string;
  new: string;
  change?: string;
  user_sees?: string;
}

/** `code-judge breaks`: apply each break alone to the clean copy, run the tests, and put the file back. */
export function applyBreaks(out: string): string {
  const { run, P, rubric } = loadRun(out);
  down(out); // a product that still runs can hold a port that the tests need
  const units: Unit[] = readJson(P.map).units;
  const picked: { places: Place[]; spare: Place[] } = readJson(P.places);
  const baseline = readIf(P.runs);
  const written: Break[] = readIf<{ breaks?: Break[] }>(path.join(P.agents, 'breaker.yaml'))?.breaks ?? [];
  const files = walk(P.clean, new Set(rubric.ignore));
  const every: { cmd: Command; cwd: string }[] = run.result?.checks?.test
    ? run.result.checks.test.map((cmd) => ({ cmd: { cmd }, cwd: P.clean }))
    : units.flatMap((u) => testCommands(u.adapter, path.join(P.clean, u.path), unitFiles(u, units, files)).map((cmd) => ({ cmd, cwd: path.join(P.clean, u.path) })));
  // A test command that fails on the code as it is shows a break only when more tests fail than before. That needs
  // a count of failed tests in its output. With no count, the breaks are judged with the other commands.
  // Two units can have the same test command, so the folder is part of the key.
  const keyOf = (cmd: string, cwd: string) => `${path.relative(P.clean, cwd) || '.'}: ${cmd}`;
  const before = new Map<string, { pass: boolean; code?: number; failed?: number | null }>((baseline?.testCommands ?? []).map((t: any) => [`${t.cwd ?? '.'}: ${t.cmd}`, t]));
  const counted = (key: string) => typeof before.get(key)?.failed === 'number' && before.get(key)!.failed! > 0;
  const red = new Set<string>([...before].filter(([key, t]) => !t.pass && !counted(key)).map(([key]) => key));
  const redCounted = [...before].filter(([key, t]) => !t.pass && counted(key)).map(([key, t]) => `${key} (${t.failed} red)`);
  const commands = every.filter((c) => !red.has(keyOf(c.cmd.cmd, c.cwd)));

  if (!every.length || units.every((u) => u.testLines === 0)) {
    writeJson(P.breaks, { status: 'no-tests', results: [], caught: 0, valid: 0 });
    return 'no tests: Tests is 0';
  }
  if (!baseline?.testCommands || !commands.length) {
    writeJson(P.breaks, { status: 'red-baseline', results: [], caught: 0, valid: 0, note: baseline?.testCommands ? 'every test command fails on the code as it is, so the tests cannot show a break' : '`code-judge runs` did not run before the breaks' });
    return 'the tests fail on the code as it is: Tests is 0';
  }

  const results: any[] = [];
  let valid = 0;
  for (const place of [...picked.places, ...picked.spare]) {
    if (valid >= rubric.tests.breaks) break;
    const entry = written.find((b) => b.id === place.id);
    const file = path.join(P.clean, place.file);
    const original = read(file);
    const lines = original.split('\n');
    const base = { id: place.id, file: place.file, line: place.line, change: entry?.change, user_sees: entry?.user_sees };
    if (!entry || typeof entry.new !== 'string') {
      results.push({ ...base, status: 'no-break', note: 'the breaker wrote no break for this place' });
      continue;
    }
    if (lines[place.line - 1]?.trim() !== place.text.trim() || entry.new.trim() === place.text.trim()) {
      results.push({ ...base, status: 'no-break', note: 'the break changes nothing, or the line is not the place' });
      continue;
    }
    const replaced = [...lines.slice(0, place.line - 1), ...(entry.new === '' ? [] : entry.new.split('\n')), ...lines.slice(place.line)];
    const patch = [`--- a/${place.file}`, `+++ b/${place.file}`, `@@ -${place.line} +${place.line} @@`, `-${lines[place.line - 1]}`, ...(entry.new === '' ? [] : entry.new.split('\n').map((l) => `+${l}`)), ''].join('\n');
    const patchFile = path.join(P.evidence, 'breaks', `${place.id}.patch`);
    write(patchFile, patch);
    try {
      fs.writeFileSync(file, replaced.join('\n'));
      const unit = unitOf(place.file, units)!;
      const unitDir = path.join(P.clean, unit.path);
      const build = fileBuildCommand(unit.adapter, unitDir, unit.path === '.' ? place.file : place.file.slice(unit.path.length + 1));
      if (build && sh(build.cmd, { cwd: unitDir, timeout: rubric.timeouts.build, env: build.env }).code !== 0) {
        results.push({ ...base, status: 'no-build', note: 'the break does not build: the next place takes its turn' });
        continue;
      }
      valid++;
      let caughtBy: string | undefined;
      let log = '';
      for (const c of commands) {
        const r = sh(c.cmd.cmd, { cwd: c.cwd, timeout: rubric.timeouts.tests, env: c.cmd.env });
        log += `$ ${c.cmd.cmd}\nexit ${r.code}\n${tail(r.out + r.err, 25)}\n\n`;
        const was = before.get(keyOf(c.cmd.cmd, c.cwd));
        // Green before: any failure catches the break. Red before: more failed tests, or another exit code.
        const now = failedCount(r.out + r.err);
        const caughtHere = was?.pass !== false ? r.code !== 0 : r.code !== 0 && ((now !== null && now > (was.failed ?? 0)) || (was.code !== undefined && r.code !== was.code));
        if (caughtHere) {
          caughtBy = keyOf(c.cmd.cmd, c.cwd);
          break;
        }
      }
      write(path.join(P.evidence, 'breaks', `${place.id}.txt`), log);
      results.push({ ...base, status: caughtBy ? 'caught' : 'missed', by: caughtBy, evidence: path.relative(P.out, patchFile) });
    } finally {
      fs.writeFileSync(file, original);
    }
  }
  const caught = results.filter((r) => r.status === 'caught').length;
  writeJson(P.breaks, { status: valid ? 'done' : 'no-breaks', results, caught, valid, red: [...red], redCounted });
  return [`breaks: ${caught} of ${valid} caught`, ...results.filter((r) => r.status === 'missed').map((r) => `  missed ${r.id} ${r.file}:${r.line} — ${r.change ?? ''}`)].join('\n');
}
