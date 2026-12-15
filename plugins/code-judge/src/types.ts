// The shapes of rubric.yaml and of the files in a run folder.
import path from 'node:path';
import { PLUGIN, die, exists, readJson, readYaml } from './util.js';

export type Angle = 'works' | 'code' | 'tests' | 'docs' | 'ship';
export const ANGLES: Angle[] = ['works', 'code', 'tests', 'docs', 'ship'];
export type AdapterName = 'node' | 'python' | 'go' | 'generic';
export type Kind = 'api' | 'ui' | 'service' | 'cli' | 'library' | 'infra' | 'unknown';

export interface Cap {
  over?: number;
  criterion?: string;
  line?: string;
  level: number;
}

export interface Rubric {
  version: number;
  weights: Record<Angle, number>;
  works: { asked: number; defects: number; defects_per_item: number; defects_budget: number; review_slice_lines: number; runs: number; p1: number; p2: number; slow_data_factor: number; slow_cost_factor: number };
  code: { criteria: string[]; judges: number; unstable_spread: number; read_limit_lines: number; used_without_import?: string[]; caps: Record<string, Cap | Cap[]>; levels: Record<string, Record<string, string>>; kinds: Record<string, string> };
  tests: { breaks: number; spare: number; seed: string; flaky_penalty: number; history_min_commits: number };
  docs: { lines: string[]; caps: Record<string, Cap>; levels: Record<string, Record<string, string>>; files: string[]; records: string[]; machinery: string[]; never_run?: string[] };
  ship: { checks: string[]; ci_without_tests: number };
  compare: { same: number; far: number; little: number; min_runs: number };
  blind: { remove: string[]; ids: string[]; tools: string[] };
  ignore: string[];
  timeouts: { install: number; build: number; lint: number; tests: number; start: number };
  tools: Record<string, string>;
  selftest: { repeat_total: number; repeat_angle: number; no_rise_slack: number };
}

export const loadRubric = (): Rubric => readYaml<Rubric>(path.join(PLUGIN, 'rubric.yaml'));
export const pluginVersion = (): string => readJson(path.join(PLUGIN, '.claude-plugin', 'plugin.json')).version;

export interface Unit {
  path: string; // '.' for the root
  adapter: AdapterName;
  kind: Kind;
  stack: { language: string; runtime?: string; frameworks: string[]; data: string[]; dependencies: string[] };
  codeLines: number;
  testLines: number;
  share: number; // of the code that is not a test, 0 to 1
  changed?: string[]; // with --base
}

export interface ChecklistItem {
  id: string;
  text: string;
  how: 'browser' | 'http' | 'shell' | 'file' | 'measure';
  run?: string;
  url?: string;
  path?: string;
  metric?: string;
  max?: number;
  expect?: { exit?: number; stdout?: string; status?: number; body?: string; contains?: string };
}

export interface TaskFile {
  task: string;
  idea?: string;
  technologies?: string[];
  also_count?: Angle[];
  checklist: ChecklistItem[];
}

export interface ResultFile {
  result: string;
  tool?: string;
  tree?: { repo: string; ref: string };
  start?: { install?: string; run?: string; health?: string };
  checks?: { test?: string[] };
  units?: { path: string; kind: Kind }[];
  cost?: { usd?: number; minutes?: number };
}

export interface Run {
  plugin: string;
  rubric: number;
  model: string;
  mode: 'project' | 'task';
  source: string;
  commit: string;
  base?: string;
  task?: TaskFile;
  result?: ResultFile;
  started: string;
  out: string;
  // Set by `defects-again`: the reviewers, the reproducers and the merger of this run are from a later run of them.
  defectsAgain?: { plugin: string; rubric: number; at: string };
}

/** The folders and files of one run. Everything a score needs is under `out`. */
export function paths(out: string) {
  const p = (...parts: string[]) => path.join(out, ...parts);
  return {
    out,
    run: p('run.json'),
    clean: p('clean'), // the tree as it is; `runs` installs into it
    blind: p('blind'), // for the Code judges and the reviewers
    docsCopy: p('docs-copy'), // for the docs judge: keeps the spec folders
    docsRun: p('docs-run'), // a fresh tree, for the commands that the docs give
    map: p('map.json'),
    metrics: p('metrics.json'),
    docs: p('docs.json'),
    places: p('places.json'),
    runs: p('runs.json'),
    ship: p('ship.json'),
    breaks: p('breaks.json'),
    checklist: p('checklist.json'),
    checked: p('evidence.json'),
    agents: p('agents'),
    evidence: p('evidence'),
    pid: p('product.json'),
    scorecardJson: p('scorecard.json'),
    scorecardMd: p('scorecard.md'),
  };
}
export type Paths = ReturnType<typeof paths>;

export function loadRun(out: string): { run: Run; P: Paths; rubric: Rubric } {
  const P = paths(path.resolve(out));
  if (!exists(P.run)) die(`no run in ${out}: start with \`code-judge prepare\``);
  return { run: readJson<Run>(P.run), P, rubric: loadRubric() };
}
