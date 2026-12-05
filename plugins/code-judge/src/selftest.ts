// The proof of the judge. A judge that passes no test is an opinion. The script makes the flawed copies from their
// patches, and checks the scorecards against what each copy must show. Scoring the copies is the job of the skill.
import fs from 'node:fs';
import path from 'node:path';
import { ANGLES, type Angle, loadRubric } from './types.js';
import type { Scorecard } from './total.js';
import { hideNames } from './blind.js';
import { die, exists, home, matchAny, q, readJson, readYaml, round1, sh, sha, walk, write, writeJson } from './util.js';

interface Copy {
  patch: string;
  on?: string; // another copy that this one is made on top of
  mode: 'task' | 'project';
  check: 2 | 4;
  what: string;
  drop?: string[]; // each of these must drop
  drop_any?: string[]; // at least one of these must drop
  no_rise?: string[]; // none of these may go up
  full?: string[]; // each of these has all its points
  same?: string[]; // each of these stays
  free?: Angle[]; // angles that may move
}
interface SelftestFile {
  base: { repo: string; ref: string; task: string; result: string };
  copies: Record<string, Copy>;
  owner?: { results: string[] };
}

const load = (file: string) => ({ spec: readYaml<SelftestFile>(file), dir: path.dirname(path.resolve(file)) });

export function selftestList(file: string): string {
  const { spec, dir } = load(file);
  const rel = (p: string) => path.resolve(dir, p);
  return [
    `base: ${spec.base.repo} at ${spec.base.ref}`,
    `task file: ${rel(spec.base.task)}`,
    `result file: ${rel(spec.base.result)}`,
    '',
    'Scores that the proof needs (the name of the run folder, then how to score it):',
    '  base-task-1, base-task-2, base-task-3 — the base, task mode, three times from zero (check 1)',
    '  base-project — the base, project mode',
    ...Object.entries(spec.copies).map(([name, c]) => `  ${name} — ${c.mode} mode${c.on ? `, on top of ${c.on}` : ''}, check ${c.check}: ${c.what}`),
    '',
    'Make the tree of a copy with `code-judge selftest make <name> --file <this file> --to <folder>`.',
  ].join('\n');
}

/** Make the tree of one copy: the base at its commit, then the patches. `base` makes the plain base. */
export function selftestMake(name: string, file: string, to: string): string {
  const { spec, dir } = load(file);
  const target = path.resolve(to, name);
  if (exists(target)) fs.rmSync(target, { recursive: true, force: true });
  fs.mkdirSync(target, { recursive: true });
  const repo = home(spec.base.repo);
  const r = sh(`git -C ${q(repo)} archive ${q(spec.base.ref)} | tar -x -C ${q(target)}`);
  if (r.code !== 0) die(`cannot take ${spec.base.ref} from ${repo}: ${r.err.trim()}`);
  const chain: string[] = [];
  for (let at: string | undefined = name === 'base' ? undefined : name; at; at = spec.copies[at].on) {
    if (!spec.copies[at]) die(`no copy ${at} in ${file}`);
    chain.unshift(at);
  }
  for (const step of chain) {
    const patch = path.resolve(dir, spec.copies[step].patch);
    if (!exists(patch)) die(`the patch of ${step} is missing: ${patch}`);
    const applied = sh(`git apply -p1 --whitespace=nowarn ${q(patch)}`, { cwd: target });
    if (applied.code !== 0) die(`${patch} does not apply: ${applied.err.trim()}`);
  }
  const copy = spec.copies[name];
  return [`tree: ${target}`, `mode: ${copy?.mode ?? 'task or project'}`, `task file: ${path.resolve(dir, spec.base.task)}`, `result file: ${path.resolve(dir, spec.base.result)}`].join('\n');
}

/** The value at a path of a scorecard: `total`, an angle (`code`), or a line of an angle (`code.simple`). */
function value(card: Scorecard, at: string): number | null {
  if (at === 'total') return card.total;
  const [angle, line] = at.split('.') as [Angle, string | undefined];
  if (!card.angles[angle]) return die(`no angle ${angle}`);
  return line ? (card.angles[angle].lines[line]?.points ?? null) : card.angles[angle].score;
}
const maxOf = (card: Scorecard, at: string) => {
  const [angle, line] = at.split('.') as [Angle, string | undefined];
  return line ? card.angles[angle].lines[line].max : 100;
};

/** Three blind folders and a form, for check 3: only the owner can rank the results. */
export function selftestOwner(file: string, to: string): string {
  const { spec, dir } = load(file);
  const results = spec.owner?.results ?? [];
  if (results.length !== 3) die(`${file} needs \`owner.results\` with three entries: a copy name, or a result file`);
  const rubric = loadRubric();
  const letters = ['X', 'Y', 'Z'];
  const order = [...results].sort((a, b) => sha(rubric.tests.seed + a).localeCompare(sha(rubric.tests.seed + b)));
  const key: Record<string, string> = {};
  order.forEach((entry, i) => {
    const target = path.resolve(to, letters[i]);
    fs.rmSync(target, { recursive: true, force: true });
    if (spec.copies[entry] || entry === 'base') {
      selftestMake(entry, file, to);
      fs.renameSync(path.resolve(to, entry), target);
    } else {
      const result = readYaml(path.resolve(dir, entry));
      fs.mkdirSync(target, { recursive: true });
      const r = sh(`git -C ${q(home(result.tree.repo))} archive ${q(result.tree.ref)} | tar -x -C ${q(target)}`);
      if (r.code !== 0) die(`cannot take ${result.tree.ref}: ${r.err.trim()}`);
    }
    for (const name of rubric.blind.remove) fs.rmSync(path.join(target, name), { recursive: true, force: true });
    // The same copy that the judges read: no machinery of a tool, no tool name, no id.
    for (const rel of walk(target, new Set(rubric.ignore))) if (matchAny(rel, rubric.docs.machinery)) fs.rmSync(path.join(target, rel), { force: true });
    hideNames(target, walk(target, new Set(rubric.ignore)), rubric);
    key[letters[i]] = entry;
  });
  writeJson(path.resolve(to, 'key.json'), key);
  write(
    path.resolve(to, 'form.md'),
    ['# Check 3 · your order', '', 'Three folders hold three results of the same task: `X`, `Y` and `Z`. Read the code of each. About 30 minutes.', '', 'Judge by your five values: clean, SOLID, easy to read, as simple as possible, follows the defined technologies.', '', 'Then write the file `owner.yaml` next to this form, best first:', '', '```yaml', 'order: [X, Y, Z]', 'why: one line for each, if you want', '```', '', 'Do not open `key.json` before you wrote your order.', ''].join('\n'),
  );
  return `three blind folders and form.md are in ${path.resolve(to)}`;
}

export function selftestCheck(file: string, runsDir: string): string {
  const { spec } = load(file);
  const rubric = loadRubric();
  const slack = (rubric.selftest as any).no_rise_slack ?? 5;
  const card = (name: string): Scorecard | undefined => {
    const p = path.resolve(runsDir, name, 'scorecard.json');
    return exists(p) ? readJson(p) : undefined;
  };
  const rows: string[] = ['| Check | What | Result | Detail |', '|:--|:--|:--|:--|'];
  const verdicts: boolean[] = [];
  const row = (check: string, what: string, pass: boolean | null, detail: string) => {
    rows.push(`| ${check} | ${what} | ${pass === null ? 'not scored yet' : pass ? 'pass' : 'FAIL'} | ${detail} |`);
    if (pass !== null) verdicts.push(pass);
  };

  // Check 1: repeat.
  const repeats = [1, 2, 3].map((n) => card(`base-task-${n}`)).filter((c): c is Scorecard => !!c);
  if (repeats.length < 3) row('1', 'Repeat: the same result three times', null, `${repeats.length} of 3 scorecards`);
  else {
    const spread = (values: (number | null)[]) => Math.max(...values.map((v) => v ?? 0)) - Math.min(...values.map((v) => v ?? 0));
    const totalSpread = round1(spread(repeats.map((c) => c.total)));
    const angleSpreads = ANGLES.filter((a) => repeats[0].angles[a].counts).map((a) => ({ a, s: round1(spread(repeats.map((c) => c.angles[a].score))) }));
    const worst = angleSpreads.sort((x, y) => y.s - x.s)[0];
    row('1', 'Repeat: the same result three times', totalSpread <= rubric.selftest.repeat_total && worst.s <= rubric.selftest.repeat_angle, `totals ${repeats.map((c) => c.total).join(', ')} (spread ${totalSpread}, limit ${rubric.selftest.repeat_total}); most moved angle: ${worst.a} by ${worst.s} (limit ${rubric.selftest.repeat_angle})`);
  }

  // Checks 2 and 4: each copy against its base.
  for (const [name, copy] of Object.entries(spec.copies)) {
    const mine = card(name);
    const base = copy.on ? card(copy.on) : copy.mode === 'task' ? card('base-task-1') : card('base-project');
    const label = `${name}: ${copy.what}`;
    const hasRule = copy.drop || copy.drop_any || copy.no_rise || copy.full || copy.same;
    if (!hasRule) continue;
    if (!mine || (!base && (copy.drop || copy.drop_any || copy.no_rise || copy.same))) {
      row(String(copy.check), label, null, !mine ? `no scorecard for ${name}` : 'no scorecard for its base');
      continue;
    }
    const problems: string[] = [];
    const facts: string[] = [];
    const delta = (at: string) => {
      const a = value(mine, at);
      const b = value(base!, at);
      facts.push(`${at} ${b ?? 'n/a'} → ${a ?? 'n/a'}`);
      return a === null || b === null ? null : a - b;
    };
    for (const at of copy.drop ?? []) {
      const d = delta(at);
      if (d === null || d >= 0) problems.push(`${at} did not drop`);
    }
    if (copy.drop_any) {
      const ds = copy.drop_any.map(delta);
      if (!ds.some((d) => d !== null && d < 0)) problems.push(`none of ${copy.drop_any.join(', ')} dropped`);
    }
    for (const at of copy.no_rise ?? []) {
      const d = delta(at);
      if (d !== null && d > slack) problems.push(`${at} went up by ${round1(d)}`);
    }
    for (const at of copy.same ?? []) {
      const d = delta(at);
      if (d === null || Math.abs(d) > 2) problems.push(`${at} moved`);
    }
    for (const at of copy.full ?? []) {
      const v = value(mine, at);
      facts.push(`${at} ${v ?? 'n/a'}`);
      if (v === null || v < maxOf(mine, at)) problems.push(`${at} is not full`);
    }
    if (copy.check === 2 && base) {
      const named = new Set([...(copy.drop ?? []), ...(copy.drop_any ?? []), ...(copy.no_rise ?? []), ...(copy.same ?? [])].map((at) => at.split('.')[0]));
      for (const a of ANGLES.filter((x) => !named.has(x) && !(copy.free ?? []).includes(x) && mine.angles[x].counts)) {
        const d = (mine.angles[a].score ?? 0) - (base.angles[a].score ?? 0);
        if (Math.abs(d) > rubric.selftest.repeat_angle) problems.push(`${a} moved by ${round1(d)}, and it had no reason to`);
      }
    }
    row(String(copy.check), label, problems.length === 0, problems.length ? problems.join('; ') : facts.join('; '));
  }

  // Check 3: the owner's order.
  const ownerFile = path.resolve(runsDir, 'owner', 'owner.yaml');
  const keyFile = path.resolve(runsDir, 'owner', 'key.json');
  if (!exists(ownerFile) || !exists(keyFile)) row('3', "The owner's order of three results", null, 'waits for the owner: `code-judge selftest owner`, then the owner writes owner.yaml');
  else {
    const key: Record<string, string> = readJson(keyFile);
    const owner: string[] = readYaml(ownerFile).order;
    const scored = Object.entries(key).map(([letter, entry]) => ({ letter, card: card(spec.copies[entry] || entry === 'base' ? (entry === 'base' ? 'base-task-1' : entry) : path.basename(entry, path.extname(entry))) }));
    if (scored.some((s) => !s.card)) row('3', "The owner's order of three results", null, 'a result of the three has no scorecard');
    else {
      const judge = [...scored].sort((a, b) => (b.card!.angles.code.score ?? 0) - (a.card!.angles.code.score ?? 0)).map((s) => s.letter);
      row('3', "The owner's order of three results", judge.join() === owner.join(), `owner ${owner.join(' > ')}; judge (Code angle) ${judge.join(' > ')}`);
    }
  }

  const done = verdicts.length;
  const failed = verdicts.filter((v) => !v).length;
  const text = ['# code-judge · selftest', '', ...rows, '', failed ? `**${failed} of ${done} checks FAIL.** Change the rubric, a prompt or a script, and run all checks again. Never change a check to make it pass.` : `${done} checks pass. The judge is ready only when no line says "not scored yet".`, ''].join('\n');
  write(path.resolve(runsDir, 'selftest-report.md'), text);
  return text;
}
