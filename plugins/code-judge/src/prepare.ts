// `code-judge prepare`: everything a score needs before the product runs and before an agent starts. The clean copy,
// the map, the blind copy, the Docs copy, the metrics, the doc scan and the places for the breaks.
import fs from 'node:fs';
import path from 'node:path';
import { pickPlaces, testUpkeep } from './breaks.js';
import { scanDocs } from './docs.js';
import { buildMap } from './map.js';
import { measure } from './metrics.js';
import { type ResultFile, type Run, type TaskFile, loadRubric, paths, pluginVersion } from './types.js';
import { hideNames } from './blind.js';
import { asRepo, copyFiles, die, exists, home, isText, matchAny, q, read, readYaml, sh, walk, write, writeJson } from './util.js';

export interface PrepareArgs {
  source?: string;
  out?: string;
  task?: string;
  result?: string;
  base?: string;
  model?: string;
}

/** The files of a tree: what git tracks or would track, else every file outside the ignored folders. */
function listFiles(dir: string, ignore: Set<string>): string[] {
  const ok = (rel: string) => !rel.split('/').some((part) => ignore.has(part)) && exists(path.join(dir, rel)) && fs.lstatSync(path.join(dir, rel)).isFile();
  if (exists(path.join(dir, '.git'))) {
    const r = sh('git ls-files -co --exclude-standard -z', { cwd: dir });
    if (r.code === 0) return r.out.split('\0').filter(Boolean).filter(ok).sort();
  }
  return walk(dir, ignore);
}

export function prepare(args: PrepareArgs): string {
  const rubric = loadRubric();
  const ignore = new Set(rubric.ignore);
  const task = args.task ? readYaml<TaskFile>(home(args.task)) : undefined;
  const result = args.result ? readYaml<ResultFile>(home(args.result)) : undefined;
  if (task && !Array.isArray(task.checklist)) die(`${args.task}: a task file needs a checklist`);

  let source = path.resolve(home(args.source ?? '.'));
  const stamp = new Date().toISOString().replace(/[-:]/g, '').replace(/\..*/, '').replace('T', '-');
  const label = result?.result ?? path.basename(source);
  const P = paths(path.resolve(args.out ?? path.join('.code-judge', `${label}-${stamp}`)));
  if (exists(P.run)) die(`${P.out} already holds a run: give another --out`);
  fs.mkdirSync(P.clean, { recursive: true });

  let commit = 'no git';
  if (result?.tree) {
    source = path.resolve(home(result.tree.repo));
    const r = sh(`git -C ${q(source)} archive ${q(result.tree.ref)} | tar -x -C ${q(P.clean)}`);
    if (r.code !== 0) die(`cannot take ${result.tree.ref} from ${source}: ${r.err.trim()}`);
    commit = sh(`git -C ${q(source)} rev-parse ${q(result.tree.ref)}`).out.trim();
    for (const name of rubric.ignore) fs.rmSync(path.join(P.clean, name), { recursive: true, force: true });
  } else {
    if (!exists(source)) die(`no folder ${source}`);
    copyFiles(source, P.clean, listFiles(source, ignore));
    const head = sh('git rev-parse HEAD', { cwd: source });
    if (head.code === 0) commit = head.out.trim() + (sh('git status --porcelain', { cwd: source }).out.trim() ? ' (with changes that are not committed)' : '');
  }
  const files = walk(P.clean, ignore);
  if (!files.length) die(`${source} holds no file to judge`);
  asRepo(P.clean);
  // The default run folder is in the project. It keeps itself out of the project's `git status`.
  const parent = path.dirname(P.out);
  if (path.basename(parent) === '.code-judge' && !exists(path.join(parent, '.gitignore'))) write(path.join(parent, '.gitignore'), '*\n');

  const run: Run = {
    plugin: pluginVersion(),
    rubric: rubric.version,
    model: args.model ?? 'unknown',
    mode: task ? 'task' : 'project',
    source,
    commit,
    base: args.base,
    task,
    result,
    started: new Date().toISOString(),
    out: P.out,
  };

  // What a tool leaves behind is never the project's code: the map, the metrics and the places do not see it.
  const fromTool = (rel: string, root = '') => rel.startsWith(root) && rubric.blind.remove.includes(rel.slice(root.length).split('/')[0]);
  const projectFiles = files.filter((f) => !fromTool(f) && !matchAny(f, rubric.docs.machinery));
  const units = buildMap(P.clean, projectFiles, result);
  if (args.base && !result?.tree) {
    const changed = sh(`git diff --name-only ${q(args.base)}`, { cwd: source }).out.split('\n').filter(Boolean);
    for (const unit of units) unit.changed = changed.filter((f) => unit.path === '.' || f.startsWith(`${unit.path}/`));
  }
  writeJson(P.map, { units });

  // The blind copy: no folder that a tool leaves behind, at the root or at the root of a unit.
  const roots = units.filter((u) => u.path !== '.').map((u) => `${u.path}/`);
  const blindFiles = projectFiles.filter((f) => !roots.some((root) => fromTool(f, root)));
  copyFiles(P.clean, P.blind, blindFiles);
  // The copy hides every tool name and every id, and keeps the line, so a line number is the same in both copies.
  const leaks = hideNames(P.blind, blindFiles, rubric);

  // The Docs copy keeps the spec folders. Only the machinery of a tool goes.
  copyFiles(P.clean, P.docsCopy, files.filter((f) => !matchAny(f, rubric.docs.machinery)));

  const metrics = measure(P.clean, blindFiles, units, rubric);
  writeJson(P.metrics, { ...metrics, blindLeaks: { count: leaks.length, lines: leaks.slice(0, 20) }, history: testUpkeep(source, result?.tree?.ref, rubric) });
  const docs = scanDocs(P.clean, files, units, rubric);
  writeJson(P.docs, docs);
  const places = pickPlaces(P.clean, blindFiles, units, rubric);
  writeJson(P.places, places);
  writeJson(P.run, run);
  fs.mkdirSync(P.agents, { recursive: true });
  fs.mkdirSync(P.evidence, { recursive: true });

  const lines = [
    `OUT ${P.out}`,
    `mode: ${run.mode}${task ? ` (${task.task}, ${task.checklist.length} items)` : ''} · commit ${commit.slice(0, 12)}`,
    'units:',
    ...units.map((u) => `  ${u.path} — ${u.kind}, ${u.adapter}, ${u.codeLines} code lines, ${u.testLines} test lines, share ${Math.round(u.share * 100)}%`),
    `docs: ${docs.files.length ? `${docs.files.length} files, ${docs.records.length} records` : 'none — Docs is 0, start no docs judge'}`,
    `places for breaks: ${places.places.length}${units.every((u) => u.testLines === 0) ? ' — no tests: Tests is 0, start no breaker' : ''}`,
    `blind copy: ${leaks.length} lines named a tool or an id; the copy hides the name`,
    ...(metrics.na.length ? ['not measured:', ...metrics.na.map((n) => `  ${n}`)] : []),
  ];
  return lines.join('\n');
}
