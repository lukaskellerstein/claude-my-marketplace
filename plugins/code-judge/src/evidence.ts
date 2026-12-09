// Evidence or nothing. `code-judge check-evidence` reads what the agents wrote and checks every place they name:
// the file exists, the line exists. A reason with no real place is dropped. A judge that is left with a level under 5
// and no reason runs one more time.
import fs from 'node:fs';
import path from 'node:path';
import { type Paths, type Unit, loadRun, pluginVersion } from './types.js';
import { die, exists, read, readIf, readJson, readYaml, slug, writeJson } from './util.js';

export interface Reason {
  file?: string;
  line?: number;
  doc?: string;
  doc_line?: number;
  code?: string;
  code_line?: number;
  why?: string;
}
export interface Leveled {
  level: number;
  reasons: Reason[];
}
export interface Checked {
  judges: Record<string, { run: number; file: string; ok: boolean; dropped: number; levels: Record<string, Leveled> }[]>;
  docsJudge?: { ok: boolean; dropped: number; lines: Record<string, Leveled> };
  // `given`: the id as the reviewer wrote it, when two reviewers wrote the same one and `id` got the reviewer's name.
  findings: { id: string; given?: string; unit: string; source: string; severity: string; kind?: string; title: string; file: string; line: number; when?: string; effect?: string }[];
  shown: { id: string; severity: string; title: string; file?: string; line?: number; how?: string; evidence: string; also?: string[]; cause?: string }[];
  notShown: string[];
  rerun: string[];
  notes: string[];
}

const lineCount = new Map<string, number>();
/** True when `file` exists under one of the roots and has that line. */
function real(roots: string[], file: unknown, line: unknown): boolean {
  if (typeof file !== 'string' || !file.trim()) return false;
  for (const root of roots) {
    const full = path.join(root, file.replace(/^\.\//, ''));
    if (!full.startsWith(root) || !exists(full) || !fs.statSync(full).isFile()) continue;
    if (!lineCount.has(full)) lineCount.set(full, read(full).split('\n').length);
    const n = Number(line);
    return Number.isInteger(n) && n >= 1 && n <= lineCount.get(full)!;
  }
  return false;
}
const tryRead = (file: string): any => {
  try {
    return readYaml(file);
  } catch {
    return undefined;
  }
};

/**
 * Two reviewers can find one defect at two lines: the reviewer of a unit and the reviewer of the contracts, or one
 * wrong rule seen at two places. The merger (an agent) names such groups. A group counts one time, with the highest
 * severity of its findings, under the title of the first finding that has that severity. Returns how many findings
 * no longer count on their own.
 */
export function applyMerge(checked: Checked, groups: unknown): number {
  let merged = 0;
  for (const group of Array.isArray(groups) ? groups : []) {
    const ids: string[] = Array.isArray(group?.ids) ? group.ids.map(String) : [];
    // A merger can add the name of the reviewer to an id that has none (`BAC-7@backend`): that still means BAC-7.
    const named = (id: string) => checked.shown.find((s) => s.id === id) ?? checked.shown.find((s) => s.id === id.replace(/@.*$/, ''));
    const same = [...new Set(ids.map(named).filter((s) => s !== undefined))];
    const first = same.find((s) => s.severity === 'P1') ?? same[0];
    const rest = same.filter((s) => s !== first);
    if (!first || !rest.length) continue;
    for (const other of rest) {
      first.also = [...(first.also ?? []), other.id, ...(other.also ?? [])];
      checked.shown.splice(checked.shown.indexOf(other), 1);
      merged++;
    }
    if (typeof group.why === 'string' && group.why.trim()) first.cause = group.why.trim();
  }
  return merged;
}

const mergerFile = (agents: string) => path.join(agents, 'merger.yaml');

/**
 * Two reviewers can give the same id: version 0.1 gave the reviewers of `backend` and of `backup` the prefix BAC. Then
 * a result of a reproducer found the wrong finding, and two defects counted as one. Such an id gets the name of its
 * reviewer. Safe to call again.
 */
function uniqueIds(findings: Checked['findings']): void {
  const sources = new Map<string, Set<string>>();
  for (const f of findings) sources.set(f.given ?? f.id, (sources.get(f.given ?? f.id) ?? new Set<string>()).add(f.source));
  for (const f of findings) {
    if (f.given || sources.get(f.id)!.size < 2) continue;
    f.given = f.id;
    f.id = `${f.id}@${f.source}`;
  }
}

/**
 * The shown findings, from the results of the reproducers. A reproducer has the findings of one reviewer, and its file
 * name says which one: so its result finds its own finding, also when another reviewer gave the same id.
 */
function countShown(P: Paths, checked: Checked): Set<string> {
  checked.shown = [];
  checked.notShown = [];
  const tried = new Set<string>();
  const places = new Map<string, Checked['shown'][number]>();
  const files = exists(P.agents) ? fs.readdirSync(P.agents).filter((f) => /^reproducer(-.*)?\.yaml$/.test(f)).sort() : [];
  for (const name of files) {
    const source = /^reproducer-(.*)\.yaml$/.exec(name)?.[1];
    const data = tryRead(path.join(P.agents, name));
    for (const f of Array.isArray(data?.findings) ? data.findings : []) {
      const named = (x: Checked['findings'][number]) => x.id === String(f.id) || x.given === String(f.id);
      const finding = checked.findings.find((x) => named(x) && x.source === source) ?? checked.findings.find(named);
      if (!finding || tried.has(finding.id)) continue;
      tried.add(finding.id);
      const evidence = typeof f.evidence === 'string' ? path.resolve(P.out, f.evidence) : '';
      const proven = f.shown === true && evidence.startsWith(P.out) && exists(evidence) && fs.statSync(evidence).size > 0;
      if (!proven) {
        checked.notShown.push(finding.id);
        continue;
      }
      const severity = /^P[12]$/.test(f.severity) ? f.severity : finding.severity;
      // Two reviewers can find the same defect (the reviewer of a unit, and the reviewer of the contracts). A defect
      // at the same file and line counts one time, with the higher of the two severities.
      const place = `${finding.unit === '.' ? '' : `${finding.unit}/`}${finding.file}:${finding.line}`;
      const same = places.get(place);
      if (same) {
        same.also = [...(same.also ?? []), finding.id];
        if (severity === 'P1') same.severity = 'P1';
      } else {
        const entry = { id: finding.id, severity, title: finding.title, file: place.replace(/:\d+$/, ''), line: finding.line, how: f.how, evidence: path.relative(P.out, evidence) };
        places.set(place, entry);
        checked.shown.push(entry);
      }
    }
  }
  return tried;
}

/** Count the shown findings, join the ones with one cause, and say what the skill does next. */
function shownLines(P: Paths, checked: Checked): string[] {
  uniqueIds(checked.findings);
  const tried = countShown(P, checked);
  const same = checked.shown.reduce((n, x) => n + (x.also?.length ?? 0), 0);
  const shownAtAPlace = checked.shown.length;
  const mergerRan = exists(mergerFile(P.agents));
  const merged = mergerRan ? applyMerge(checked, tryRead(mergerFile(P.agents))?.groups) : 0;
  // The reviewers whose findings no reproducer has tried yet: the skill starts one reproducer for each.
  const toShow = [...new Set(checked.findings.filter((f) => !tried.has(f.id)).map((f) => f.source))];
  return [
    `findings: ${checked.findings.length} with a real place, ${shownAtAPlace} shown${same ? ` (${same} more name the place of another one, and do not count again)` : ''}`,
    ...(toShow.length ? [`SHOW: ${toShow.join(', ')}`] : []),
    // The merger runs last: it needs every shown finding. One finding has nothing to be joined with.
    ...(mergerRan ? [`causes: ${merged} findings have the cause of another one, and do not count again; ${checked.shown.length} count`] : !toShow.length && shownAtAPlace > 1 ? ['MERGE: merger'] : []),
  ];
}

/**
 * `code-judge recount`: for a stored run whose copies of the code are gone, so `check-evidence` cannot check a place
 * again. It counts the shown findings again from evidence.json and the results of the reproducers and the merger.
 */
export function recount(out: string): string {
  const { P } = loadRun(out);
  const checked = readIf<Checked>(P.checked) ?? die(`no evidence.json in ${out}: \`check-evidence\` writes it`);
  const lines = shownLines(P, checked);
  writeJson(P.checked, checked);
  return lines.join('\n');
}

/**
 * `code-judge defects-again`: the first step of the skill `defects`. For a run that is complete, when only the way
 * that defects are found or counted has changed. The reviewers, the reproducers and the merger run again, so what
 * they wrote the first time goes away. Every other result of the run stays: the judges and the testers are the slow
 * part of a score, and they do not run again.
 */
export function defectsAgain(out: string): string {
  const { run, P, rubric } = loadRun(out);
  for (const need of [P.map, P.metrics, P.blind, P.clean]) if (!exists(need)) die(`${need} is missing: \`defects-again\` needs a run folder with its copies of the code`);
  let removed = 0;
  for (const name of exists(P.agents) ? fs.readdirSync(P.agents) : []) {
    if (!/^(reviewer-.*|reproducer(-.*)?|merger)\.yaml$/.test(name)) continue;
    fs.rmSync(path.join(P.agents, name));
    removed++;
  }
  fs.rmSync(P.checked, { force: true });
  fs.rmSync(path.join(P.evidence, 'defects'), { recursive: true, force: true });
  // The scorecard counted the findings that are gone now. Without it, a run that stops early shows no old total.
  for (const card of [P.scorecardJson, P.scorecardMd]) fs.rmSync(card, { force: true });
  run.defectsAgain = { plugin: pluginVersion(), rubric: rubric.version, at: new Date().toISOString() };
  writeJson(P.run, run);
  return [`OUT ${P.out}`, `mode: ${run.mode}`, `defects again: removed ${removed} result files of the reviewers, the reproducers and the merger, their proofs and the old scorecard; every other result of the run stays`].join('\n');
}

export function checkEvidence(out: string): string {
  const { P, rubric } = loadRun(out);
  const units: Unit[] = readJson(P.map).units;
  const checked: Checked = { judges: {}, findings: [], shown: [], notShown: [], rerun: [], notes: [] };
  const agentFiles = exists(P.agents) ? fs.readdirSync(P.agents) : [];

  for (const unit of units) {
    const roots = [path.join(P.blind, unit.path), P.blind];
    checked.judges[unit.path] = [];
    for (let run = 1; run <= rubric.code.judges; run++) {
      const name = `judge-${slug(unit.path)}-${run}`;
      const file = path.join(P.agents, `${name}.yaml`);
      if (!exists(file)) continue;
      const data = tryRead(file);
      const levels: Record<string, Leveled> = {};
      let dropped = 0;
      let ok = !!data?.levels;
      for (const criterion of rubric.code.criteria) {
        const entry = data?.levels?.[criterion];
        const level = Number(entry?.level);
        const all: Reason[] = Array.isArray(entry?.reasons) ? entry.reasons : [];
        const reasons = all.filter((r) => real(roots, r.file, r.line));
        dropped += all.length - reasons.length;
        if (!Number.isInteger(level) || level < 1 || level > 5 || (level < 5 && !reasons.length)) ok = false;
        else levels[criterion] = { level, reasons };
      }
      checked.judges[unit.path].push({ run, file: `agents/${name}.yaml`, ok, dropped, levels });
      if (!ok) checked.rerun.push(name);
    }
  }

  const docsFile = path.join(P.agents, 'docs-judge.yaml');
  if (exists(docsFile)) {
    const data = tryRead(docsFile);
    const lines: Record<string, Leveled> = {};
    let dropped = 0;
    let ok = !!data?.lines;
    for (const line of rubric.docs.lines.filter((l) => l !== 'start')) {
      const entry = data?.lines?.[line];
      const level = Number(entry?.level);
      const all: Reason[] = Array.isArray(entry?.reasons) ? entry.reasons : [];
      // The doc place must be real. A code place is checked when the reason gives one.
      const reasons = all.filter((r) => real([P.docsCopy], r.doc, r.doc_line) && (r.code === undefined || r.code === null || real([P.docsCopy], r.code, r.code_line)));
      dropped += all.length - reasons.length;
      if (!Number.isInteger(level) || level < 0 || level > 5 || (level > 0 && level < 5 && !reasons.length)) ok = false;
      else lines[line] = { level, reasons };
    }
    checked.docsJudge = { ok, dropped, lines };
    if (!ok) checked.rerun.push('docs-judge');
  }

  for (const name of agentFiles.filter((f) => /^reviewer-.*\.yaml$/.test(f))) {
    const data = tryRead(path.join(P.agents, name));
    const unit: string = data?.unit ?? '.';
    for (const f of Array.isArray(data?.findings) ? data.findings : []) {
      if (real([path.join(P.blind, unit), P.blind], f.file, f.line) && /^P[12]$/.test(f.severity) && f.id) checked.findings.push({ ...f, id: String(f.id), unit, source: name.replace(/^reviewer-|\.yaml$/g, '') });
      else checked.notes.push(`a finding of ${name} was dropped: no real place, no id, or no P1 or P2`);
    }
  }

  // One reproducer for each reviewer that wrote a finding: a project with many units has too many findings for one.
  const lines = shownLines(P, checked);
  writeJson(P.checked, checked);
  const judged = Object.values(checked.judges).flat();
  return [
    `judges: ${judged.filter((j) => j.ok).length} of ${judged.length} ok, ${judged.reduce((s, j) => s + j.dropped, 0)} reasons dropped`,
    ...(checked.docsJudge ? [`docs judge: ${checked.docsJudge.ok ? 'ok' : 'not ok'}, ${checked.docsJudge.dropped} reasons dropped`] : []),
    ...lines,
    checked.rerun.length ? `RERUN: ${checked.rerun.join(', ')}` : 'rerun: none',
  ].join('\n');
}
