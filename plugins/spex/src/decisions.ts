// The project's decision list: what later specs must follow until a spec replaces it.
//
// A lasting decision stays in the spec that made it. Nothing is copied: the list is computed, as `spex index`
// computes the live records. Three homes, one id each:
//
//   requirements.yaml decisions[]           the analyst's, by you or by an agent   DEC-<feature>-S<n>
//   tasks.yaml design.decisions[] lasting   the planner's, always by an agent      DEC-<feature>-T<n>
//   specs/decisions-seed.yaml               a project's decisions from before spex DEC-<spec>-<n>
//
// A decision is accepted once its spec is closed (status.yaml says review, done). It stays accepted until a closed
// spec supersedes it. The close of that spec writes `status: superseded` where the old one lives, as it sets a
// superseded record to `retired`; the list also counts a supersede of a closed spec that the file does not show yet.

import { join } from 'node:path';
import { stringify } from 'yaml';
import { pathMatches } from './glob.js';
import { fileExists, loadYaml, writeText } from './io.js';
import { validate } from './schema.js';
import { SPECS_DIR, featureDirs, loadFeature } from './specs.js';
import { isClosed, readState } from './state.js';
import type { Feature, Finding } from './types.js';

export const SEED_FILE = `${SPECS_DIR}/decisions-seed.yaml`;
export const DECISION_ID = /^DEC-(\d{3})-([ST]?)(\d+)$/;

export type DecisionStatus = 'accepted' | 'superseded' | 'open';

export interface LoggedDecision {
  /** DEC-007-S2, DEC-007-T1, or DEC-002-1 for a seeded one. */
  id: string;
  /** The number of the spec that made it: 007. */
  feature: string;
  text: string;
  why?: string;
  by: 'you' | 'agent';
  paths: string[];
  supersedes?: string;
  superseded_by?: string;
  /** accepted: its spec is closed and nothing closed replaced it. open: its spec is not closed yet. */
  status: DecisionStatus;
  source: 'spec' | 'tasks' | 'seed';
  /** The repo-relative file that holds it, and its place in that file: where the close writes `superseded`. */
  file: string;
  at: (string | number)[];
  /** The spec folder, absent for a seeded one. */
  dir?: string;
}

/** The lasting decisions one spec made, as it is on disk. `closed` says if its spec is closed. */
export function featureDecisions(feature: Feature, closed: boolean): LoggedDecision[] {
  const out: LoggedDecision[] = [];
  const reqs = feature.requirements;
  const status = (s?: string): DecisionStatus => (s === 'superseded' ? 'superseded' : closed ? 'accepted' : 'open');
  (reqs?.decisions ?? []).forEach((d, i) => {
    out.push({
      id: `DEC-${reqs!.feature}-S${d.id.slice(1)}`,
      feature: reqs!.feature,
      text: d.text,
      why: d.why,
      by: d.by,
      paths: d.paths,
      supersedes: d.supersedes,
      superseded_by: d.superseded_by,
      status: status(d.status),
      source: 'spec',
      file: feature.requirementsPath,
      at: ['decisions', i],
      dir: feature.dir,
    });
  });
  const tasks = feature.tasks;
  (tasks?.design?.decisions ?? []).forEach((d, i) => {
    if (!d.lasting) return;
    out.push({
      id: `DEC-${tasks!.feature}-T${d.id.slice(1)}`,
      feature: tasks!.feature,
      text: d.text,
      why: d.why,
      by: 'agent',
      paths: d.paths ?? ['**'],
      supersedes: d.supersedes,
      superseded_by: d.superseded_by,
      status: status(d.status),
      source: 'tasks',
      file: feature.tasksPath,
      at: ['design', 'decisions', i],
      dir: feature.dir,
    });
  });
  return out;
}

interface SeedEntry {
  id: string;
  spec: string;
  text: string;
  why?: string;
  by: 'you' | 'agent';
  paths: string[];
  status?: 'superseded';
  superseded_by?: string;
}

/** The seeded decisions, from specs/decisions-seed.yaml. A seeded decision is accepted from the start. */
export function seedDecisions(root: string): { decisions: LoggedDecision[]; findings: Finding[] } {
  const abs = join(root, SEED_FILE);
  if (!fileExists(abs)) return { decisions: [], findings: [] };
  const { data, finding } = loadYaml(abs, 'SEED-YAML');
  if (finding) return { decisions: [], findings: [finding] };
  const errs = validate('seed', data);
  if (errs.length) return { decisions: [], findings: errs.map((e) => ({ severity: 'error', code: 'SEED-SCHEMA', message: e, path: SEED_FILE, fix: 'Only spex seed-decisions writes this file, and the close marks an entry superseded. Undo the change by hand with git.' })) };
  const entries = (data as { decisions: SeedEntry[] }).decisions;
  return {
    findings: [],
    decisions: entries.map((e, i) => ({
      id: e.id,
      feature: e.spec,
      text: e.text,
      why: e.why,
      by: e.by,
      paths: e.paths,
      superseded_by: e.superseded_by,
      status: e.status === 'superseded' ? 'superseded' : 'accepted',
      source: 'seed',
      file: SEED_FILE,
      at: ['decisions', i],
    })),
  };
}

/**
 * Every decision of the project, as the folder `root` holds it: the lasting decisions of each spec folder, and the
 * seed. A decision that a closed spec supersedes counts as superseded, also when its file does not say so yet.
 */
export function projectDecisions(root: string): { decisions: LoggedDecision[]; findings: Finding[] } {
  const seed = seedDecisions(root);
  const decisions = [...seed.decisions];
  for (const dir of featureDirs(root)) decisions.push(...featureDecisions(loadFeature(root, dir), isClosed(readState(root, dir))));
  for (const d of decisions) {
    if (d.status !== 'accepted') continue;
    const by = decisions.find((x) => x.supersedes === d.id && x.status !== 'open');
    if (by) {
      d.status = 'superseded';
      d.superseded_by ??= by.id;
    }
  }
  return { decisions, findings: seed.findings };
}

export const acceptedOnly = (all: LoggedDecision[]): LoggedDecision[] => all.filter((d) => d.status === 'accepted');

/** One line, the readable view and the format a seed list is written in. */
export const decisionLine = (d: LoggedDecision): string => `${d.id}  ${d.text}  (${d.feature}, ${d.by})  # ${d.paths.join(', ')}`;

/** The accepted decisions that bind one of these files. A `**` decision binds every file. */
export function decisionsFor(accepted: LoggedDecision[], files: string[]): LoggedDecision[] {
  return accepted.filter((d) => d.paths.some((p) => p === '**' || files.some((f) => pathMatches(p, f))));
}

export const listBytes = (accepted: LoggedDecision[]): number => Buffer.byteLength(accepted.map(decisionLine).join('\n'), 'utf8');

/** The project list in full: the readable view, and the DEC-LIST-SIZE warning past the limit. */
export function decisionListSize(accepted: LoggedDecision[], limit: number): Finding[] {
  const bytes = listBytes(accepted);
  if (bytes <= limit) return [];
  return [{ severity: 'warning', code: 'DEC-LIST-SIZE', message: `the project's decision list is ${bytes} bytes (${accepted.length} decisions), above limits.decisions_bytes ${limit}`, fix: 'Every plan reads the whole list. Supersede what no longer holds, keep each text to one sentence, or raise the limit in .spex/config.yaml.' }];
}

const LINE = /^(DEC-(\d{3})-(\d+))\s{2,}(.+?)\s{2,}\((\d{3})(?:,\s*(you|agent))?\)\s*#\s*(.+)$/;
const BECAUSE = /\s+(?:—|--)\s+because\s+/;

/** One line of a seed list → an entry, or the reason it is no line. Blank lines and lines that start with # are skipped by the caller. */
export function parseSeedLine(line: string): SeedEntry | string {
  if (/^DEC-\d{3}-[ST]\d+\s/.test(line)) return 'a seeded id has no letter: DEC-002-1 (S and T name the decisions of a spex spec)';
  const m = LINE.exec(line.trim());
  if (!m) return 'expected `DEC-002-1  <text>  (002)  # <paths>`, with two spaces between the parts';
  const [, id, idSpec, , body, spec, by, globs] = m;
  if (idSpec !== spec) return `the id names spec ${idSpec}, the line names (${spec})`;
  const [text, why] = body.split(BECAUSE, 2).map((s) => s.trim());
  const paths = globs.split(',').map((s) => s.trim()).filter(Boolean);
  if (text.length < 5) return 'the text is too short';
  if (!paths.length) return 'no path after #: write ** for the whole project';
  return { id, spec, text, ...(why ? { why } : {}), by: (by as 'you' | 'agent' | undefined) ?? 'agent', paths };
}

const SEED_HEADER = '# The decisions this project had before spex, from a list a person checked. Written once by\n# `spex seed-decisions`. Only the close of a later spec changes it: it marks an entry superseded.\n';

/** Parse a whole list. Errors name the line. */
export function parseSeedList(text: string, path: string): { entries: SeedEntry[]; findings: Finding[] } {
  const entries: SeedEntry[] = [];
  const findings: Finding[] = [];
  const seen = new Set<string>();
  text.split('\n').forEach((raw, i) => {
    const line = raw.trimEnd();
    if (!line.trim() || line.trim().startsWith('#')) return;
    const e = parseSeedLine(line);
    if (typeof e === 'string') findings.push({ severity: 'error', code: 'SEED-LINE', message: `${path}:${i + 1}: ${e}`, path, fix: 'Correct the line, or remove it, then run spex seed-decisions again.' });
    else if (seen.has(e.id)) findings.push({ severity: 'error', code: 'SEED-LINE', message: `${path}:${i + 1}: ${e.id} is on the list twice`, path, fix: 'Keep one of them.' });
    else {
      seen.add(e.id);
      entries.push(e);
    }
  });
  if (!entries.length && !findings.length) findings.push({ severity: 'error', code: 'SEED-LINE', message: `${path} has no decision line`, path, fix: 'One line for each decision: `DEC-002-1  <text>  (002)  # <paths>`.' });
  return { entries, findings };
}

export function writeSeed(root: string, entries: SeedEntry[]): void {
  writeText(join(root, SEED_FILE), SEED_HEADER + stringify({ decisions: entries }, { lineWidth: 0 }));
}
