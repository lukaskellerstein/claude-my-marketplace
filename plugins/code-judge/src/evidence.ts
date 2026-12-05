// Evidence or nothing. `code-judge check-evidence` reads what the agents wrote and checks every place they name:
// the file exists, the line exists. A reason with no real place is dropped. A judge that is left with a level under 5
// and no reason runs one more time.
import fs from 'node:fs';
import path from 'node:path';
import { type Unit, loadRun } from './types.js';
import { exists, read, readJson, readYaml, slug, writeJson } from './util.js';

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
  findings: { id: string; unit: string; source: string; severity: string; kind?: string; title: string; file: string; line: number; when?: string; effect?: string }[];
  shown: { id: string; severity: string; title: string; file?: string; line?: number; how?: string; evidence: string; also?: string[] }[];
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
  const reproduced = agentFiles.filter((f) => /^reproducer(-.*)?\.yaml$/.test(f)).flatMap((name) => {
    const data = tryRead(path.join(P.agents, name));
    return Array.isArray(data?.findings) ? data.findings : [];
  });
  const places = new Map<string, Checked['shown'][number]>();
  for (const f of reproduced) {
    const finding = checked.findings.find((x) => x.id === String(f.id));
    const evidence = typeof f.evidence === 'string' ? path.resolve(P.out, f.evidence) : '';
    const proven = f.shown === true && evidence.startsWith(P.out) && exists(evidence) && fs.statSync(evidence).size > 0;
    if (finding && proven) {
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
    } else if (finding) checked.notShown.push(finding.id);
  }

  writeJson(P.checked, checked);
  // The reviewers whose findings no reproducer has tried yet: the skill starts one reproducer for each.
  const tried = new Set(reproduced.map((f: any) => String(f.id)));
  const toShow = [...new Set(checked.findings.filter((f) => !tried.has(f.id)).map((f) => f.source))];
  const same = checked.shown.reduce((n, x) => n + (x.also?.length ?? 0), 0);
  const judged = Object.values(checked.judges).flat();
  return [
    `judges: ${judged.filter((j) => j.ok).length} of ${judged.length} ok, ${judged.reduce((s, j) => s + j.dropped, 0)} reasons dropped`,
    ...(checked.docsJudge ? [`docs judge: ${checked.docsJudge.ok ? 'ok' : 'not ok'}, ${checked.docsJudge.dropped} reasons dropped`] : []),
    `findings: ${checked.findings.length} with a real place, ${checked.shown.length} shown${same ? ` (${same} more name the place of another one, and do not count again)` : ''}`,
    ...(toShow.length ? [`SHOW: ${toShow.join(', ')}`] : []),
    checked.rerun.length ? `RERUN: ${checked.rerun.join(', ')}` : 'rerun: none',
  ].join('\n');
}
