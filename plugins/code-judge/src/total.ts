// `code-judge total`: the only place where a number of the scorecard is computed. A skill never computes one: it
// passes what the agents wrote to the script, and the script writes scorecard.json and scorecard.md.
import fs from 'node:fs';
import path from 'node:path';
import { TEST_PATTERNS } from './adapters.js';
import type { Checked } from './evidence.js';
import type { Metrics, UnitMetrics } from './metrics.js';
import { ANGLES, type Angle, type Rubric, type Unit, loadRun } from './types.js';
import { median, readIf, readJson, round1, round2, write, writeJson } from './util.js';

export interface Line {
  points: number | null; // null: this line did not run, or cannot apply
  max: number;
  note: string;
}
export interface AngleScore {
  score: number | null;
  counts: boolean;
  lines: Record<string, Line>;
}
interface Criterion {
  runs: number[];
  median: number | null;
  cap: number | null; // the lowest cap that a metric sets
  capWhy: string[];
  level: number | null;
  unstable: boolean;
  reasons: string[];
}
export interface Scorecard {
  label: string;
  total: number | null;
  partial: Angle[];
  invalid?: string;
  mode: 'project' | 'task';
  task?: string;
  tool?: string;
  cost?: { usd?: number; minutes?: number };
  weights: Record<Angle, number>;
  angles: Record<Angle, AngleScore>;
  code: { codeLines: number; units: Record<string, { share: number; kind: string; adapter: string; codeLines: number; criteria: Record<string, Criterion> }> };
  detail: Record<string, string[]>;
  versions: { plugin: string; rubric: number; model: string; commit: string; date: string; tools: Record<string, string>; defectsAgain?: { plugin: string; rubric: number; date: string } };
  notes: string[];
}

const angleScore = (lines: Record<string, Line>): number | null => {
  const ran = Object.values(lines).filter((l) => l.points !== null);
  const max = ran.reduce((sum, l) => sum + l.max, 0);
  return ran.length && max ? round1((100 * ran.reduce((sum, l) => sum + l.points!, 0)) / max) : null;
};

/** The weighted mean of the angles that count and that have a score. */
export function totalOf(angles: Record<Angle, AngleScore>, weights: Record<Angle, number>): number | null {
  const counted = ANGLES.filter((a) => angles[a].counts && angles[a].score !== null);
  const weight = counted.reduce((sum, a) => sum + weights[a], 0);
  return weight ? round1(counted.reduce((sum, a) => sum + weights[a] * angles[a].score!, 0) / weight) : null;
}

/** The caps that the metrics of one unit set. A metric can cap a level, never raise one. */
export function capsFor(m: UnitMetrics, rubric: Rubric, sizeFactor?: number): { criterion: string; level: number; why: string }[] {
  const caps: { criterion: string; level: number; why: string }[] = [];
  const c = rubric.code.caps as Record<string, any>;
  const add = (key: string, when: boolean, why: string) => when && caps.push({ criterion: c[key].criterion, level: c[key].level, why });
  add('copied_share', m.copiedShare !== null && m.copiedShare > c.copied_share.over, `copied code is ${m.copiedShare}% of the lines`);
  add('import_cycle', !!m.importCycles?.length, `import cycle: ${m.importCycles?.[0]?.join(' ↔ ')}`);
  add('function_lines', !!m.maxLength && m.maxLength.value > c.function_lines.over, `${m.maxLength?.file}:${m.maxLength?.line} is ${m.maxLength?.value} lines long`);
  add('complexity', !!m.maxComplexity && m.maxComplexity.value > c.complexity.over, `${m.maxComplexity?.file}:${m.maxComplexity?.line} has complexity ${m.maxComplexity?.value}`);
  add('cognitive', !!m.maxCognitive && m.maxCognitive.value > c.cognitive.over, `${m.maxCognitive?.file}:${m.maxCognitive?.line} has cognitive complexity ${m.maxCognitive?.value}`);
  add('unused_dependency', m.unusedDependencies.length > 0, `no file uses ${m.unusedDependencies.join(', ')}`);
  add('outside_technology', m.outsideTechnology.length > 0, `outside the defined technologies: ${m.outsideTechnology.join(', ')}`);
  if (sizeFactor !== undefined) {
    const step = [...(c.size_factor as any[])].sort((a, b) => b.over - a.over).find((s) => sizeFactor > s.over);
    if (step) caps.push({ criterion: step.criterion, level: step.level, why: `the code is ${round1(sizeFactor)} times the smallest result that passes as well` });
  }
  return caps;
}

/** The Code angle from the criteria of each unit. `extraCap` is the size cap that `compare` knows. */
export function codeAngle(code: Scorecard['code'], rubric: Rubric, extraCap?: { criterion: string; level: number; why: string }): { score: number | null; lines: Record<string, Line> } {
  const per = 100 / rubric.code.criteria.length;
  const judged = Object.values(code.units).filter((u) => rubric.code.criteria.every((c) => u.criteria[c]?.median !== null && u.criteria[c] !== undefined));
  const share = judged.reduce((sum, u) => sum + u.share, 0) || 1;
  const lines: Record<string, Line> = {};
  for (const criterion of rubric.code.criteria) {
    if (!judged.length) {
      lines[criterion] = { points: null, max: per, note: 'no judge gave a level with evidence' };
      continue;
    }
    let points = 0;
    const notes: string[] = [];
    for (const unit of judged) {
      const c = unit.criteria[criterion];
      const cap = extraCap?.criterion === criterion ? Math.min(c.cap ?? 5, extraCap.level) : c.cap;
      const level = Math.min(c.median!, cap ?? 5);
      c.level = level;
      if (extraCap?.criterion === criterion && level < Math.min(c.median!, c.cap ?? 5) + 0 && !c.capWhy.includes(extraCap.why)) c.capWhy.push(extraCap.why);
      points += (unit.share / share) * ((level - 1) / 4) * per;
      notes.push(`level ${level}${level < c.median! ? ` (capped from ${c.median})` : ''}${c.unstable ? ', unstable' : ''}`);
    }
    lines[criterion] = { points: round2(points), max: per, note: [...new Set(notes)].join('; ') };
  }
  return { score: angleScore(lines), lines };
}

/** A long text of an agent, cut for one line of the scorecard. The whole text is in the evidence file. */
const short = (text: string, max = 300) => (text.length > max ? `${text.slice(0, max).trimEnd()} …` : text);

export function total(out: string): string {
  const { run, P, rubric } = loadRun(out);
  const units: Unit[] = readJson(P.map).units;
  const metrics: Metrics & { blindLeaks?: { count: number }; history?: { commits: number; share: number | null } } = readJson(P.metrics);
  const runsData = readIf(P.runs);
  const shipData = readIf(P.ship);
  const breaksData = readIf(P.breaks);
  const docsData = readJson(P.docs);
  const checked = readIf<Checked>(P.checked);
  const asked = readIf(P.checklist);
  const notes: string[] = [];
  const detail: Record<string, string[]> = { works: [], code: [], tests: [], docs: [], ship: [] };
  const mark = (status: string) => (status === 'pass' ? '✓' : status === 'n/a' ? 'n/a' : '✗');

  // ---- Works ----
  const works: Record<string, Line> = {};
  const startFailed = runsData?.checks?.start?.status === 'fail';
  if (run.mode === 'task') {
    if (!asked) works.asked = { points: null, max: rubric.works.asked, note: 'the checklist did not run' };
    else if (startFailed) works.asked = { points: 0, max: rubric.works.asked, note: 'the product does not start: nobody can check what does not run' };
    else {
      works.asked = { points: round2((rubric.works.asked * asked.passed) / (asked.total || 1)), max: rubric.works.asked, note: `${asked.passed} of ${asked.total} items pass` };
      for (const item of asked.items.filter((i: any) => i.result !== 'pass')) detail.works.push(`asked ✗ ${item.id} ${item.text}${item.note ? ` — ${short(item.note)}` : ''}${item.evidence ? ` → ${item.evidence}` : ''}`);
    }
  }
  const reviewed = fs.existsSync(P.agents) && fs.readdirSync(P.agents).some((f) => f.startsWith('reviewer-'));
  if (!reviewed || !checked) works.defects = { points: null, max: rubric.works.defects, note: 'no reviewer ran' };
  else if (startFailed) works.defects = { points: 0, max: rubric.works.defects, note: 'the product does not start: nobody can check what does not run' };
  else {
    const secrets = runsData?.scanners?.secrets;
    const audit = runsData?.scanners?.audit;
    const twice = checked.shown.reduce((n, f) => n + (f.also?.length ?? 0), 0);
    const p1 = checked.shown.filter((f) => f.severity === 'P1').length + (secrets?.status === 'found' ? 1 : 0);
    const p2 = checked.shown.filter((f) => f.severity === 'P2').length + (audit?.status === 'holes' ? 1 : 0);
    // A larger task has more places for a defect, so in task mode the budget grows with the checklist. Project mode
    // has no checklist: its budget is fixed.
    const penalty = rubric.works.p1 * p1 + rubric.works.p2 * p2;
    const items = run.mode === 'task' ? (run.task?.checklist.length ?? 0) : 0;
    const budget = items ? rubric.works.defects_per_item * items : rubric.works.defects_budget;
    works.defects = {
      points: round2(Math.max(0, rubric.works.defects * (1 - penalty / budget))),
      max: rubric.works.defects,
      note: `${p1} P1, ${p2} P2 shown: ${penalty} of a budget of ${budget}${items ? ` (${rubric.works.defects_per_item} for each of ${items} items)` : ''}; ${checked.notShown.length} that nobody could show do not count${twice ? `; ${twice} name the place or the cause of another finding and count one time` : ''}`,
    };
    for (const f of checked.shown) detail.works.push(`defect ${f.severity} ${f.title} (${f.file}:${f.line})${f.also?.length ? ` [also ${f.also.join(', ')}]` : ''}${f.cause ? ` [one cause: ${f.cause}]` : ''} → ${f.evidence}`);
    if (secrets?.status === 'found') detail.works.push(`defect P1 a secret in a file: ${secrets.findings.slice(0, 3).join(', ')}`);
    if (audit?.status === 'holes') detail.works.push(`defect P2 dependencies with a known hole: ${audit.holes.slice(0, 5).join(', ')}`);
    for (const s of [secrets, audit]) if (s?.status === 'n/a' && s.note) notes.push(s.note);
    if (secrets?.status !== 'n/a' && secrets?.note) notes.push(`secrets: ${secrets.note}`);
    if (audit?.note && audit.status !== 'n/a') notes.push(audit.note);
  }
  if (!runsData) works.runs = { points: null, max: rubric.works.runs, note: '`code-judge runs` did not run' };
  else {
    const names = ['install', 'start', 'build', 'lint', 'tests'];
    const applies = names.filter((n) => runsData.checks[n].status !== 'n/a');
    const passes = applies.filter((n) => runsData.checks[n].status === 'pass');
    works.runs = { points: applies.length ? round2((rubric.works.runs * passes.length) / applies.length) : null, max: rubric.works.runs, note: names.map((n) => `${n} ${mark(runsData.checks[n].status)}`).join(' · ') };
    for (const n of names.filter((x) => runsData.checks[x].status === 'fail')) detail.works.push(`runs ✗ ${n}: ${runsData.checks[n].note}${runsData.checks[n].evidence ? ` → ${runsData.checks[n].evidence}` : ''}`);
    const p = runsData.perf ?? {};
    const measured = [p.installSeconds !== undefined && `install ${p.installSeconds} s`, p.startSeconds !== undefined && `start ${p.startSeconds} s`, p.responseMs !== undefined && `response ${p.responseMs} ms`, p.memoryMb !== undefined && `memory ${p.memoryMb} MB`, p.tests !== undefined && `${p.tests} tests`].filter(Boolean);
    if (measured.length) detail.works.push(`measured, no points: ${measured.join(' · ')}`);
    if (runsData.sandboxed) notes.push('the script ran inside the sandbox: tests that need a browser can be skipped');
  }

  // ---- Code ----
  const code: Scorecard['code'] = { codeLines: units.reduce((sum, u) => sum + u.codeLines, 0), units: {} };
  const allowed: string[] | undefined = (run.task as any)?.allowed_dependencies;
  for (const unit of units.filter((u) => u.codeLines > 0)) {
    const m = metrics.units[unit.path];
    if (allowed) m.outsideTechnology = m.dependencies.filter((d) => !allowed.includes(d));
    const caps = capsFor(m, rubric);
    const judges = (checked?.judges[unit.path] ?? []).filter((j) => j.ok);
    const criteria: Record<string, Criterion> = {};
    for (const criterion of rubric.code.criteria) {
      const levels = judges.map((j) => j.levels[criterion].level);
      const mine = caps.filter((c) => c.criterion === criterion);
      const reasons = judges.flatMap((j) => j.levels[criterion].reasons.map((r) => `${r.file}:${r.line} ${r.why ?? ''}`.trim()));
      criteria[criterion] = {
        runs: levels,
        median: levels.length ? median(levels) : null,
        cap: mine.length ? Math.min(...mine.map((c) => c.level)) : null,
        capWhy: mine.map((c) => c.why),
        level: null,
        unstable: levels.length > 1 && Math.max(...levels) - Math.min(...levels) >= rubric.code.unstable_spread,
        reasons: [...new Set(reasons)].slice(0, 6),
      };
    }
    code.units[unit.path] = { share: unit.share, kind: unit.kind, adapter: unit.adapter, codeLines: unit.codeLines, criteria };
    if (judges.length && judges.length < rubric.code.judges) notes.push(`unit ${unit.path}: ${judges.length} of ${rubric.code.judges} judge runs gave evidence that holds`);
    if (unit.kind === 'unknown') notes.push(`unit ${unit.path}: the signs for its kind disagree, so the kind is unknown`);
  }
  const codeResult = codeAngle(code, rubric);
  for (const [unitPath, u] of Object.entries(code.units)) {
    detail.code.push(`unit ${unitPath} — ${u.kind}, ${u.adapter}, ${u.codeLines} lines, share ${Math.round(u.share * 100)}%`);
    for (const criterion of rubric.code.criteria) {
      const c = u.criteria[criterion];
      if (c.median === null) continue;
      detail.code.push(`  ${criterion}: runs ${c.runs.join(' ')} → level ${c.level}${c.unstable ? ' (unstable)' : ''}${c.level! < c.median ? ` — cap: ${c.capWhy.join('; ')}` : ''}`);
      if (c.level! < 5 && c.reasons[0]) detail.code.push(`    ${c.reasons[0]}`);
    }
  }
  if (metrics.blindLeaks?.count) notes.push(`${metrics.blindLeaks.count} lines named a tool or an id of a tool; the blind copy hides the name`);
  for (const n of metrics.na) notes.push(n);

  // ---- Tests ----
  const tests: Record<string, Line> = {};
  if (!breaksData) tests.breaks = { points: null, max: 100, note: '`code-judge breaks` did not run' };
  else if (breaksData.status === 'no-tests') tests.breaks = { points: 0, max: 100, note: 'the project has no tests' };
  else if (breaksData.status === 'red-baseline') tests.breaks = { points: 0, max: 100, note: breaksData.note };
  else if (!breaksData.valid) tests.breaks = { points: null, max: 100, note: 'no break could be made' };
  else {
    const flaky: string[] = runsData?.flaky ?? [];
    const points = Math.max(0, round1((100 * breaksData.caught) / breaksData.valid) - (flaky.length ? rubric.tests.flaky_penalty : 0));
    tests.breaks = { points, max: 100, note: `${breaksData.caught} of ${breaksData.valid} breaks caught${flaky.length ? `, −${rubric.tests.flaky_penalty} for a flaky test (${flaky.join(', ')})` : ''}` };
    for (const r of breaksData.results.filter((x: any) => x.status === 'missed')) detail.tests.push(`missed ${r.id} ${r.file}:${r.line} — ${r.change ?? 'a break'}; a user would see: ${r.user_sees ?? '?'} → ${r.evidence}`);
    if (breaksData.valid < rubric.tests.breaks) notes.push(`only ${breaksData.valid} of ${rubric.tests.breaks} breaks could be made`);
    if (breaksData.redCounted?.length) notes.push(`${breaksData.redCounted.join(', ')}: red on the code as it is, so a break is caught there only when more tests fail`);
    if (breaksData.red?.length) notes.push(`\`${breaksData.red.join('`, `')}\` fails on the code as it is: the breaks were judged with the other test commands`);
  }
  const coverage = (runsData?.coverage ?? []).map((c: any) => `${c.cmd}: ${round1(c.lines ?? 0)}% lines${c.branches !== undefined ? `, ${round1(c.branches)}% branches` : ''}`);
  detail.tests.push(`coverage, no points: ${coverage.length ? coverage.join('; ') : 'n/a'}`);
  const history = metrics.history;
  detail.tests.push(`kept up to date, no points: ${history?.share !== null && history?.share !== undefined ? `${history.share}% of ${history.commits} commits that change code also change a test` : 'n/a (too few commits)'}`);

  // ---- Docs ----
  const docs: Record<string, Line> = {};
  const per = 100 / rubric.docs.lines.length;
  if (!docsData.files.length) for (const line of rubric.docs.lines) docs[line] = { points: 0, max: per, note: 'no doc file' };
  else {
    const start = docsData.start as Record<string, { status: string; cmd?: string; note?: string; evidence?: string }> | undefined;
    if (!start) docs.start = { points: null, max: per, note: 'the commands of the docs did not run' };
    else {
      const applies = Object.entries(start).filter(([, r]) => r.status !== 'n/a');
      const passes = applies.filter(([, r]) => r.status === 'pass');
      docs.start = { points: applies.length ? round2((per * passes.length) / applies.length) : null, max: per, note: Object.entries(start).map(([name, r]) => `${name} ${r.status === 'missing' ? '✗ not in the docs' : mark(r.status)}`).join(' · ') };
      for (const [name, r] of applies.filter(([, x]) => x.status !== 'pass')) detail.docs.push(`start ✗ ${name}: ${r.cmd ? `\`${r.cmd}\` ` : ''}${r.note ?? 'fails'}${r.evidence ? ` → ${r.evidence}` : ''}`);
    }
    const caps: Record<string, { level: number; why: string }> = {};
    const dead = docsData.references;
    if (dead.share > rubric.docs.caps.dead_references.over!) caps[rubric.docs.caps.dead_references.line!] = { level: rubric.docs.caps.dead_references.level, why: `${dead.dead.length} of ${dead.checked} references lead nowhere (${dead.dead.slice(0, 3).map((d: any) => `${d.file}:${d.line} ${d.ref}`).join(', ')})` };
    if (docsData.unitsNotNamed.length) caps[rubric.docs.caps.unit_not_named.line!] = { level: rubric.docs.caps.unit_not_named.level, why: `no doc names the unit ${docsData.unitsNotNamed.join(', ')}` };
    for (const line of rubric.docs.lines.filter((l) => l !== 'start')) {
      const judged = checked?.docsJudge?.ok ? checked.docsJudge.lines[line] : undefined;
      if (!judged) {
        docs[line] = { points: null, max: per, note: 'the docs judge gave no level with evidence' };
        continue;
      }
      const level = judged.level === 0 ? 0 : Math.min(judged.level, caps[line]?.level ?? 5);
      docs[line] = { points: level === 0 ? 0 : round2(((level - 1) / 4) * per), max: per, note: level === 0 ? 'nothing to judge' : `level ${level}${level < judged.level ? ` (capped from ${judged.level}: ${caps[line].why})` : ''}` };
      const reason = judged.reasons[0];
      if (level > 0 && level < 5 && reason) detail.docs.push(`${line}: ${reason.doc}:${reason.doc_line}${reason.code ? ` against ${reason.code}:${reason.code_line}` : ''} ${reason.why ?? ''}`);
    }
  }

  // ---- Ship ----
  const shipLines: Record<string, Line> = {};
  for (const name of rubric.ship.checks) {
    const check = shipData?.checks?.[name];
    shipLines[name] = check ? { points: check.score === null ? null : round2(check.score * 20), max: 20, note: check.note } : { points: null, max: 20, note: '`code-judge ship` did not run' };
    if (check && check.status === 'fail' && check.evidence) detail.ship.push(`${name} ✗ ${check.note} → ${check.evidence}`);
  }
  if (shipData?.skipped?.length) notes.push(`ship, not checked: ${shipData.skipped.join(', ')}`);

  // ---- the total ----
  const also = run.task?.also_count ?? [];
  const counts = (a: Angle) => run.mode === 'project' || a === 'works' || a === 'code' || a === 'tests' || also.includes(a);
  const angles: Record<Angle, AngleScore> = {
    works: { score: angleScore(works), counts: counts('works'), lines: works },
    code: { score: codeResult.score, counts: counts('code'), lines: codeResult.lines },
    tests: { score: angleScore(tests), counts: counts('tests'), lines: tests },
    docs: { score: angleScore(docs), counts: counts('docs'), lines: docs },
    ship: { score: angleScore(shipLines), counts: counts('ship'), lines: shipLines },
  };
  // An angle with nothing to judge is 0, not n/a. Ship with no definition and no CI is all zeros already.
  const partial = ANGLES.filter((a) => angles[a].counts && (angles[a].score === null || Object.values(angles[a].lines).some((l) => l.points === null && /did not run|no judge|no reviewer|gave no level/.test(l.note)))).map((a) => a);
  // A stored run can get its total again from a newer rubric: the agents ran once, the numbers are computed here.
  const again = run.defectsAgain;
  if (again) notes.push(`the reviewers, the reproducers and the merger ran again on ${again.at.slice(0, 10)} with plugin ${again.plugin} (rubric ${again.rubric}); every other agent result is from ${run.started.slice(0, 10)}, plugin ${run.plugin} (rubric ${run.rubric})`);
  if ((again?.rubric ?? run.rubric) !== rubric.version) notes.push(`the agents of this run worked with rubric ${again?.rubric ?? run.rubric}; the numbers are computed with rubric ${rubric.version}`);
  if (run.mode === 'project') notes.push('project mode: Works has no Asked line');
  if (run.mode === 'task' && !also.length) notes.push('task mode: Docs and Ship show, and they do not count');
  if (run.mode === 'task') notes.push('the size cap of Simple is applied by `code-judge compare`, which sees the other results');

  const card: Scorecard = {
    label: run.result?.result ?? path.basename(run.source),
    total: totalOf(angles, rubric.weights),
    partial,
    invalid: runsData?.invalid,
    mode: run.mode,
    task: run.task?.task,
    tool: run.result?.tool,
    cost: run.result?.cost,
    weights: rubric.weights,
    angles,
    code,
    detail,
    versions: { plugin: run.plugin, rubric: rubric.version, model: run.model, commit: run.commit, date: run.started.slice(0, 10), tools: metrics.tools, ...(again ? { defectsAgain: { plugin: again.plugin, rubric: again.rubric, date: again.at.slice(0, 10) } } : {}) },
    notes: [...new Set(notes)],
  };
  writeJson(P.scorecardJson, card);
  write(P.scorecardMd, render(card));
  return render(card);
}

export function render(card: Scorecard): string {
  const show = (n: number | null) => (n === null ? 'n/a' : String(round1(n)));
  const title: Record<Angle, string> = { works: 'Works', code: 'Code', tests: 'Tests', docs: 'Docs', ship: 'Ship' };
  const out: string[] = [`# code-judge · ${card.label}`, ''];
  if (card.invalid) out.push(`**INVALID: ${card.invalid}**`, '');
  if (card.partial.length) out.push(`**Not complete: ${card.partial.map((a) => title[a]).join(', ')} did not run in full. The total is not final.**`, '');
  out.push(`**Total ${show(card.total)} / 100** · ${card.mode} mode${card.task ? ` · task ${card.task}` : ''} · commit ${card.versions.commit.slice(0, 12)} · ${card.versions.date}`, '');
  out.push('| Angle | Score | Weight | Counts | Lines |', '|:--|--:|--:|:--|:--|');
  for (const a of ANGLES) {
    const lines = Object.entries(card.angles[a].lines).map(([name, l]) => `${name} ${show(l.points)}/${round1(l.max)}`).join(' · ');
    out.push(`| ${title[a]} | ${show(card.angles[a].score)} | ${card.weights[a]} | ${card.angles[a].counts ? 'yes' : 'no'} | ${lines} |`);
  }
  for (const a of ANGLES) {
    out.push('', `## ${title[a]}`);
    for (const [name, l] of Object.entries(card.angles[a].lines)) if (a !== 'code') out.push(`- ${name}: ${l.note}`);
    for (const line of card.detail[a] ?? []) out.push(a === 'code' ? line.replace(/^(\s*)/, '$1- ') : `- ${line}`);
  }
  if (card.notes.length) out.push('', '## Skipped and notes', ...card.notes.map((n) => `- ${n}`));
  out.push('', '## Versions', `- plugin ${card.versions.plugin} · rubric ${card.versions.rubric} · model ${card.versions.model}${card.versions.defectsAgain ? ` · defects part: plugin ${card.versions.defectsAgain.plugin}, ${card.versions.defectsAgain.date}` : ''}`, `- tools: ${Object.entries(card.versions.tools).map(([k, v]) => `${k} ${v}`).join(', ')}`, `- test files: ${TEST_PATTERNS.join(' ')}`, '');
  return out.join('\n');
}
