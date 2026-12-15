// `code-judge show <role>`: what one agent needs for its job, printed by the script. So a brief to an agent is one
// line, and no skill carries paths or numbers in its own words. `code-judge plan` lists the agents of a run.
import path from 'node:path';
import { isCode, isTest } from './adapters.js';
import type { Place } from './breaks.js';
import { scripted } from './checklist.js';
import type { Checked } from './evidence.js';
import { unitFiles } from './map.js';
import type { Metrics } from './metrics.js';
import { slices } from './slices.js';
import { type Unit, loadRun } from './types.js';
import { PLUGIN, die, exists, read, readIf, readJson, slug, walk } from './util.js';

const levelTable = (levels: Record<string, Record<string, string>>) =>
  ['| | Level 5 | Level 3 | Level 1 |', '|:--|:--|:--|:--|', ...Object.entries(levels).map(([name, l]) => `| ${name} | ${l['5']} | ${l['3']} | ${l['1']} |`)].join('\n');
const CJ = `${PLUGIN}/scripts/code-judge.mjs`;


/** The agents that a score needs, one line each: the agent type, then the brief to give it as it is. */
export function plan(out: string, only?: string): string {
  const { run, P, rubric } = loadRun(out);
  const units: Unit[] = readJson(P.map).units.filter((u: Unit) => u.codeLines > 0);
  const docs = readJson(P.docs);
  const lines: string[] = ['# wave 1: start all of these in one message', ''];
  for (const unit of units) for (let n = 1; n <= rubric.code.judges; n++) lines.push(`code-judge:judge | ${P.out} unit=${unit.path} run=${n}`);
  // One reviewer for each slice of the code: their number follows the size of the code, not the number of units.
  for (const slice of slices(P.blind, walk(P.blind, new Set(rubric.ignore)), rubric)) lines.push(`code-judge:reviewer | ${P.out} unit=${slice.name}`);
  if (units.length > 1) lines.push(`code-judge:reviewer | ${P.out} unit=contracts`);
  if (docs.files.length) lines.push(`code-judge:docs-judge | ${P.out}`);
  if (units.some((u) => u.testLines > 0) && readIf(P.runs)?.testCommands?.some((t: any) => t.pass || t.failed > 0)) lines.push(`code-judge:breaker | ${P.out}`);
  const testers = run.mode === 'task' && run.task!.checklist.some((i) => !scripted(i));
  if (testers) lines.push(`code-judge:tester | ${P.out} n=1`);
  if (testers) lines.push('', '# wave 2: alone, after wave 1 (the two testers share one browser)', '', `code-judge:tester | ${P.out} n=2`);
  lines.push('', '# after `check-evidence`: one reproducer for each name on its `SHOW:` line', '', `code-judge:reproducer | ${P.out} unit=<name>`);
  lines.push('', '# last, when `check-evidence` prints `MERGE:`: one merger', '', `code-judge:merger | ${P.out}`);
  // `--only reviewer`: the skill `defects` starts the reviewers and nothing else of wave 1.
  if (only) return lines.filter((l) => l.startsWith(`code-judge:${only} | `) && !l.includes('<name>')).join('\n') || die(`the plan has no agent \`${only}\``);
  return lines.join('\n');
}

export function show(role: string, out: string, opts: { unit?: string; run?: string; n?: string }): string {
  const { run, P, rubric } = loadRun(out);
  // The merger reads only what the other agents wrote, so it also works on a stored run with no copy of the code.
  if (role === 'merger') {
    const checked = readIf<Checked>(P.checked);
    const shown = checked?.shown ?? [];
    const result = path.join(P.agents, 'merger.yaml');
    if (shown.length < 2) return 'Fewer than two shown findings. Write `groups: []` and stop.\n' + `Write your result to: ${result}`;
    const found = new Map((checked?.findings ?? []).map((f) => [f.id, f]));
    // Version 0.1 let two reproducers write one evidence file. Such a file can hold the proof of another finding.
    const shared = (file: string) => shown.filter((s) => s.evidence === file).length > 1;
    return [
      `The run folder: ${P.out} — the evidence file of each finding is named below, from this folder`,
      `Write your result to: ${result}`,
      '',
      '## Shown findings',
      ...shown.map((s) => `- ${s.id} [${s.severity}] ${s.title} — ${s.file}:${s.line}. When: ${found.get(s.id)?.when ?? '?'}. Effect: ${found.get(s.id)?.effect ?? '?'}. Shown by: ${s.how ?? '?'} → ${shared(s.evidence) ? 'no evidence file of its own: decide from this line' : s.evidence}`),
    ].join('\n');
  }
  const units: Unit[] = readJson(P.map).units;
  const metrics: Metrics & { blindLeaks?: { count: number } } = readJson(P.metrics);
  const files = walk(P.blind, new Set(rubric.ignore));
  const unit = units.find((u) => u.path === (opts.unit ?? '.'));
  const technologies = run.task?.technologies?.length
    ? `The defined technologies (from the task): ${run.task.technologies.join('; ')}`
    : unit
      ? `The declared stack (from the manifest): ${[unit.stack.language, unit.stack.runtime, ...unit.stack.frameworks, ...unit.stack.data].filter(Boolean).join(', ') || 'none declared'}. Direct dependencies: ${unit.stack.dependencies.join(', ') || 'none'}`
      : '';

  if (role === 'judge') {
    if (!unit) die(`no unit ${opts.unit}`);
    const m = metrics.units[unit.path];
    const own = unitFiles(unit, units, files).filter(isCode);
    const size = (f: string) => read(path.join(P.blind, unit.path, f)).split('\n').length;
    const code = own.filter((f) => !isTest(f)).sort((a, b) => size(b) - size(a));
    let budget = rubric.code.read_limit_lines;
    const changed = new Set((unit.changed ?? []).map((f) => (unit.path === '.' ? f : f.slice(unit.path.length + 1))));
    const picked = [...code.filter((f) => changed.has(f)), ...code.filter((f) => !changed.has(f))].filter((f) => (budget -= size(f)) >= 0 || changed.has(f));
    const top = (t: { value: number; file: string; line: number; name: string } | null) => (t ? `${t.value} (${t.file}:${t.line} ${t.name})` : 'n/a');
    return [
      `You judge unit \`${unit.path}\` (${unit.kind}, ${unit.adapter}). Read it here, and only here: ${path.join(P.blind, unit.path)}`,
      `Write your result to: ${path.join(P.agents, `judge-${slug(unit.path)}-${opts.run ?? 1}.yaml`)}`,
      '',
      technologies,
      rubric.code.kinds[unit.kind] ? `This unit is of the kind \`${unit.kind}\`. Also look for: ${rubric.code.kinds[unit.kind]}.` : '',
      '',
      '## Levels (2 and 4 lie between)',
      levelTable(rubric.code.levels),
      '',
      '## Metrics (a script measured them; they can cap a level, never raise one)',
      `- ${m.files} files, ${m.codeLines} lines of code that is not a test, ${m.testLines} lines of tests`,
      `- highest complexity of a function: ${top(m.maxComplexity)}; cognitive: ${top(m.maxCognitive)}`,
      `- longest function: ${top(m.maxLength)} lines; deepest nesting: ${top(m.maxNesting)}`,
      `- copied code: ${m.copiedShare === null ? 'n/a' : `${m.copiedShare}% of the lines`}${m.copies.length ? ` — ${m.copies.slice(0, 5).map((c) => `${c.first} = ${c.second} (${c.lines} lines)`).join('; ')}` : ''}`,
      `- import cycles: ${m.importCycles === null ? 'n/a' : m.importCycles.length ? m.importCycles.map((c) => c.join(' ↔ ')).join('; ') : 'none'}`,
      `- dependencies that no file uses: ${m.unusedDependencies.join(', ') || 'none'}`,
      '',
      `## Files to read (${picked.length} of ${code.length}${picked.length < code.length ? ', the largest first: the unit is over the size limit' : ''})`,
      ...picked.map((f) => `- ${f} (${size(f)} lines)${changed.has(f) ? ' — changed' : ''}`),
      `Tests, to read when you need them: ${own.filter(isTest).length} files.`,
      '',
      metrics.blindLeaks?.count ? 'Some lines of this copy hold the word ID or TOOL where a name was hidden. Such a line says nothing about quality.' : '',
    ].join('\n');
  }

  if (role === 'reviewer') {
    if (opts.unit === 'contracts') {
      return [
        `You review the contracts between the units: ${units.map((u) => `\`${u.path}\` (${u.kind})`).join(', ')}. Read them here: ${P.blind}`,
        `Write your result to: ${path.join(P.agents, 'reviewer-contracts.yaml')}, with \`unit: .\` and ids that start with C.`,
        'Does each unit call what the other offers, with the same paths, field names and errors? Report only a mismatch that gives a wrong result.',
      ].join('\n');
    }
    const all = slices(P.blind, files, rubric);
    const slice = all.find((s) => s.name === opts.unit) ?? die(`no slice ${opts.unit}: ${all.map((s) => s.name).join(', ') || 'the tree has no code'}`);
    return [
      `You review ${all.length > 1 ? `part ${slice.name.slice(6)} of ${all.length} of the code` : 'the code'}: ${slice.lines} lines in ${slice.files.length} files. The tree is here, and you read only here: ${P.blind}`,
      `Write your result to: ${path.join(P.agents, `reviewer-${slice.name}.yaml`)}, with \`unit: .\`, ids that start with S${slice.name.slice(6)}-, and each file as its path from the root of the tree.`,
      technologies || `The units of the tree: ${units.map((u) => `\`${u.path}\` (${u.kind}, ${[u.stack.language, ...u.stack.frameworks].filter(Boolean).join(', ') || u.adapter})`).join('; ')}`,
      `A slow path counts when ${rubric.works.slow_data_factor} times the data costs more than ${rubric.works.slow_cost_factor} times the time or the memory.`,
      // "Report only a defect whose place is in one of your files" stood here first. In the first run with it, each
      // reviewer reported exactly one finding, where a reviewer of version 0.1 reported 4 on average.
      'Report every defect that you find in your files, up to your limit. Another reviewer has the other files: leave out a defect whose file and line are not in your list. Read any other file of the tree when you need it to understand yours.',
      '',
      '## Your files',
      ...slice.files.map((f) => `- ${f.path} (${f.lines} lines)`),
    ].join('\n');
  }

  if (role === 'reproducer') {
    const checked = readIf<Checked>(P.checked);
    // `unit=<name>` gives the findings of one reviewer, and a result file of its own.
    const source = opts.unit ? slug(opts.unit) : undefined;
    const mine = (checked?.findings ?? []).filter((f) => !source || f.source === source);
    const result = path.join(P.agents, source ? `reproducer-${source}.yaml` : 'reproducer.yaml');
    if (!mine.length) return 'No finding to show. Write `findings: []` and stop.\n' + `Write your result to: ${result}`;
    return [
      `The tree, installed, to run things in: ${P.clean} (change no file of it; write helper files only under the evidence folder)`,
      `Evidence folder: ${path.join(P.evidence, 'defects')} — one file for each finding you show, named <id>.txt (or .png)`,
      `Write your result to: ${result}`,
      exists(P.pid)
        ? `The product runs at ${readJson(P.pid).url}. Leave it running: other agents use it. Start your own copy on another port when you need other settings or other data.`
        : `To have the product running: \`${CJ} up --out ${P.out}\` prints its address, \`${CJ} down --out ${P.out}\` stops it. Stop it when you are done.`,
      `A slow path is shown when ${rubric.works.slow_data_factor} times the data costs more than ${rubric.works.slow_cost_factor} times the time or the memory. Time it at two sizes.`,
      '',
      '## Findings to show',
      ...mine.map((f) => `- ${f.id} [${f.severity}${f.kind ? `, ${f.kind}` : ''}] ${f.title} — ${f.unit === '.' ? '' : `${f.unit}/`}${f.file}:${f.line}. When: ${f.when ?? '?'}. Effect: ${f.effect ?? '?'}`),
    ].join('\n');
  }

  if (role === 'breaker') {
    const picked: { places: Place[]; spare: Place[] } = readJson(P.places);
    return [
      `The tree, to read: ${P.clean}. Change no file: the script applies your breaks.`,
      `Write your result to: ${path.join(P.agents, 'breaker.yaml')}`,
      '',
      '## Places (write one break for each, also for the spare ones)',
      ...[...picked.places, ...picked.spare].map((p) => `- ${p.id} ${p.file}:${p.line} | ${p.text.trim()}`),
    ].join('\n');
  }

  if (role === 'docs-judge') {
    const docs = readJson(P.docs);
    return [
      `Read the project here, docs and code: ${P.docsCopy}`,
      `Write your result to: ${path.join(P.agents, 'docs-judge.yaml')}`,
      '',
      `## Units of the map: ${units.map((u) => `\`${u.path}\` (${u.kind})`).join(', ')}`,
      '',
      '## Levels for truth, architecture and history (2 and 4 lie between; 0: nothing to judge)',
      levelTable(rubric.docs.levels),
      '',
      '## Docs (they say what the project is now)',
      ...docs.files.filter((f: any) => f.kind === 'doc').map((f: any) => `- ${f.path} (${f.lines} lines)`),
      '## Records (specs, decision records, changelog: they say how it got there)',
      ...(docs.records.length ? docs.records.map((f: string) => `- ${f}`) : ['- none: History is level 0']),
      '',
      `## References in code font that a script found dead (${docs.references.dead.length} of ${docs.references.checked})`,
      ...docs.references.dead.slice(0, 15).map((d: any) => `- ${d.file}:${d.line} \`${d.ref}\` (${d.type})`),
    ].join('\n');
  }

  if (role === 'tester') {
    if (!run.task) die('project mode has no checklist');
    const n = Number(opts.n ?? 1);
    const product = readIf(P.pid);
    const differ: string[] | undefined = n === 3 ? readIf(P.checklist)?.differ : undefined;
    const items = run.task.checklist.filter((i) => !scripted(i) && (!differ || differ.includes(i.id)));
    return [
      `The product runs at: ${product?.url ?? `NOT RUNNING — tell the caller to run \`${CJ} up --out ${P.out}\``}`,
      `The tree of the product, to read files that an item names: ${P.clean}`,
      `It is installed. Its start command, for an item about the start: \`${run.result?.start?.run ?? 'see its manifest'}\`. Use another port and another data file than the running product when you start a second one.`,
      `Evidence folder: ${path.join(P.evidence, 'asked')} — name each file t${n}-<id>.png or t${n}-<id>.txt`,
      `Write your result to: ${path.join(P.agents, `tester-${n}.yaml`)}, with \`tester: ${n}\``,
      '',
      `## What the person asked for\n${run.task.idea ?? ''}`,
      '',
      '## Items to check',
      ...items.map((i) => `- ${i.id} (${i.how}) ${i.text}`),
    ].join('\n');
  }
  return die(`no role ${role}: judge, reviewer, reproducer, merger, breaker, docs-judge or tester`);
}

export const scorecardOf = (out: string) => (exists(path.join(out, 'scorecard.md')) ? read(path.join(out, 'scorecard.md')) : die(`no scorecard in ${out}`));
