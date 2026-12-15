// One score from the files of a run, with no agent: the tests write what the agents write. Every number of the
// scorecard is computed by hand here, and the script must give the same.
import assert from 'node:assert/strict';
import { spawnSync } from 'node:child_process';
import { existsSync, rmSync } from 'node:fs';
import { join } from 'node:path';
import { test } from 'node:test';
import { FIXTURES, cj, json, judge, prepared, put, toolsRan } from './helpers.mjs';

function scored(t) {
  const out = prepared(join(FIXTURES, 'known-ts'));
  if (!toolsRan(json(join(out, 'metrics.json')))) return t.skip('a metric tool did not run'), undefined;
  judge(out, 1, { clean: 4 });
  judge(out, 2, {});
  judge(out, 3, { clean: 4 }, { file: 'src/nope.ts', line: 1, why: 'a place that does not exist' });
  put(join(out, 'agents', 'reviewer-root.yaml'), { unit: '.', findings: [{ id: 'ROO-1', severity: 'P1', kind: 'defect', title: 'a shown defect', file: 'src/a.ts', line: 4, when: 'x', effect: 'y' }, { id: 'ROO-2', severity: 'P1', title: 'nobody can show this', file: 'src/b.ts', line: 2 }, { id: 'ROO-3', severity: 'P2', title: 'no real place', file: 'src/b.ts', line: 999 }] });
  put(join(out, 'evidence', 'defects', 'ROO-1.txt'), 'seven(5, 3) gave 1, and 0 is right');
  put(join(out, 'agents', 'reproducer-root.yaml'), { findings: [{ id: 'ROO-1', shown: true, severity: 'P2', how: 'ran it', evidence: 'evidence/defects/ROO-1.txt' }, { id: 'ROO-2', shown: true, evidence: 'evidence/defects/missing.txt' }] });
  put(join(out, 'agents', 'docs-judge.yaml'), { commands: { install: null, start: null, test: { cmd: 'npm test', file: 'README.md', line: 3 } }, lines: { truth: { level: 4, reasons: [{ doc: 'README.md', doc_line: 5, why: 'that module does not exist' }] }, architecture: { level: 0, reasons: [] }, history: { level: 0, reasons: [] } } });
  const ok = { status: 'pass', note: '' };
  put(join(out, 'runs.json'), { checks: { install: ok, start: { status: 'n/a', note: '' }, build: ok, lint: ok, tests: ok }, perf: { tests: 1 }, flaky: [], coverage: [], scanners: { audit: { status: 'ok', holes: [] }, secrets: { status: 'ok', findings: [] } } });
  put(join(out, 'breaks.json'), { status: 'done', caught: 7, valid: 10, results: [{ id: 'B03', status: 'missed', file: 'src/c.ts', line: 4, change: 'turned the condition', user_sees: 'a wrong total', evidence: 'evidence/breaks/B03.patch' }] });
  const docs = json(join(out, 'docs.json'));
  put(join(out, 'docs.json'), { ...docs, start: { install: { status: 'missing' }, start: { status: 'n/a' }, test: { status: 'pass', cmd: 'npm test' } } });
  assert.equal(cj(['ship', '--out', out]).code, 0);
  return out;
}

test('check-evidence drops a reason with no real place, and names the judge that runs again', (t) => {
  const out = scored(t);
  if (!out) return;
  const r = cj(['check-evidence', '--out', out]);
  assert.match(r.out, /judges: 2 of 3 ok, 1 reasons dropped/);
  assert.match(r.out, /RERUN: judge-root-3/);
  assert.match(r.out, /findings: 2 with a real place, 1 shown/);
  assert.doesNotMatch(r.out, /SHOW:/, 'a reproducer tried every finding');
  assert.match(cj(['show', 'reproducer', '--out', out, 'unit=.']).out, /reproducer-root\.yaml[\s\S]*- ROO-1 \[P1/);
});

test('total: every angle and the total are what the rubric says', (t) => {
  const out = scored(t);
  if (!out) return;
  cj(['check-evidence', '--out', out]);
  const r = cj(['total', '--out', out]);
  assert.equal(r.code, 0, r.err);
  const card = json(join(out, 'scorecard.json'));
  const c = card.code.units['.'].criteria;
  // Two judge runs hold: 4 and 5. The median of a pair is the lower one.
  assert.deepEqual([c.clean.runs, c.clean.median], [[4, 5], 4]);
  // The caps: copied code 38.7% (clean at 3), an import cycle (solid at 3), a dependency nobody uses (simple at 4).
  assert.deepEqual([c.clean.level, c.solid.level, c.easy_to_read.level, c.simple.level, c.technologies.level], [3, 3, 5, 4, 5]);
  assert.equal(card.angles.code.score, 75); // (0.5 + 0.5 + 1 + 0.75 + 1) × 20
  // Works, project mode: runs 15 of 15 (start is n/a), defects 25 − one shown P2 = 20. (15 + 20) ÷ 40.
  assert.equal(card.angles.works.lines.runs.points, 15);
  assert.equal(card.angles.works.lines.defects.points, 20);
  assert.equal(card.angles.works.score, 87.5);
  assert.equal(card.angles.works.lines.asked, undefined);
  assert.equal(card.angles.tests.score, 70);
  // Docs: start 1 of 2 that apply = 12.5. Truth level 4, capped at 3 by 60% dead references = 12.5. The rest is 0.
  assert.equal(card.angles.docs.lines.start.points, 12.5);
  assert.equal(card.angles.docs.lines.truth.points, 12.5);
  assert.equal(card.angles.docs.score, 25);
  // Ship: no deployment definition and no CI is 0, and it counts in project mode.
  assert.equal(card.angles.ship.score, 0);
  assert.equal(card.angles.ship.counts, true);
  assert.equal(card.total, 63.6); // (35 × 87.5 + 25 × 75 + 15 × 70 + 15 × 25 + 10 × 0) ÷ 100
  assert.equal(card.versions.model, 'test-model');
  assert.match(r.out, /\*\*Total 63\.6 \/ 100\*\*/);
  assert.match(r.out, /missed B03 src\/c\.ts:4/);
});

test('two reviewers name the same file and line: the defect counts one time', (t) => {
  const out = scored(t);
  if (!out) return;
  put(join(out, 'agents', 'reviewer-contracts.yaml'), { unit: '.', findings: [{ id: 'C-1', severity: 'P1', title: 'the same defect, seen from the other unit', file: 'src/a.ts', line: 4 }] });
  put(join(out, 'evidence', 'defects', 'C-1.txt'), 'the same wrong result');
  put(join(out, 'agents', 'reproducer-contracts.yaml'), { findings: [{ id: 'C-1', shown: true, evidence: 'evidence/defects/C-1.txt' }] });
  assert.match(cj(['check-evidence', '--out', out]).out, /1 shown \(1 more name the place of another one/);
  cj(['total', '--out', out]);
  // One defect, with the higher severity of the two: 25 − 10.
  assert.equal(json(join(out, 'scorecard.json')).angles.works.lines.defects.points, 15);
});

test('two reviewers name one cause at two places: the merger joins them, and the defect counts one time', (t) => {
  const out = scored(t);
  if (!out) return;
  put(join(out, 'agents', 'reviewer-contracts.yaml'), { unit: '.', findings: [{ id: 'C-1', severity: 'P1', title: 'the same wrong rule, named at another line', file: 'src/b.ts', line: 2, when: 'x', effect: 'y' }] });
  put(join(out, 'evidence', 'defects', 'C-1.txt'), 'the same wrong result');
  put(join(out, 'agents', 'reproducer-contracts.yaml'), { findings: [{ id: 'C-1', shown: true, how: 'ran it', evidence: 'evidence/defects/C-1.txt' }] });
  // Two places, so the script cannot know: it asks for the merger.
  assert.match(cj(['check-evidence', '--out', out]).out, /findings: 3 with a real place, 2 shown\n[\s\S]*MERGE: merger/);
  const brief = cj(['show', 'merger', '--out', out]).out;
  assert.match(brief, /merger\.yaml[\s\S]*- ROO-1 \[P2\] a shown defect — src\/a\.ts:4\. When: x\. Effect: y\. Shown by: ran it → evidence\/defects\/ROO-1\.txt/);
  assert.match(brief, /- C-1 \[P1\] .* → evidence\/defects\/C-1\.txt/);
  put(join(out, 'agents', 'merger.yaml'), { groups: [{ ids: ['ROO-1', 'C-1'], why: 'one wrong rule' }, { ids: ['C-1', 'NOPE-9'], why: 'a group with one real finding joins nothing' }] });
  const r = cj(['check-evidence', '--out', out]);
  assert.match(r.out, /2 shown\n[\s\S]*causes: 1 findings have the cause of another one, and do not count again; 1 count/);
  assert.doesNotMatch(r.out, /MERGE:/);
  const shown = json(join(out, 'evidence.json')).shown;
  // The group keeps the finding with the higher severity, and names the other one.
  assert.deepEqual([shown.length, shown[0].id, shown[0].severity, shown[0].also, shown[0].cause], [1, 'C-1', 'P1', ['ROO-1'], 'one wrong rule']);
  cj(['total', '--out', out]);
  // One defect, with the higher severity of the two: 25 − 10.
  const card = json(join(out, 'scorecard.json'));
  assert.equal(card.angles.works.lines.defects.points, 15);
  assert.match(card.detail.works.join('\n'), /defect P1 the same wrong rule, named at another line .*\[also ROO-1\] \[one cause: one wrong rule\]/);
});

test('recount: a stored run with no copy of the code gets the groups of the merger', (t) => {
  const out = scored(t);
  if (!out) return;
  put(join(out, 'agents', 'reviewer-contracts.yaml'), { unit: '.', findings: [{ id: 'C-1', severity: 'P2', title: 'the same wrong rule, named at another line', file: 'src/b.ts', line: 2 }] });
  put(join(out, 'evidence', 'defects', 'C-1.txt'), 'the same wrong result');
  put(join(out, 'agents', 'reproducer-contracts.yaml'), { findings: [{ id: 'C-1', shown: true, evidence: 'evidence/defects/C-1.txt' }] });
  cj(['check-evidence', '--out', out]);
  // The copies of the code are gone: `check-evidence` would drop every finding now, and `recount` does not.
  rmSync(join(out, 'blind'), { recursive: true });
  assert.match(cj(['recount', '--out', out]).out, /findings: 3 with a real place, 2 shown\nMERGE: merger/);
  // The merger wrote one id with the name of a reviewer that the id does not have: it still finds the finding.
  put(join(out, 'agents', 'merger.yaml'), { groups: [{ ids: ['C-1@contracts', 'ROO-1'], why: 'one wrong rule' }] });
  assert.match(cj(['recount', '--out', out]).out, /2 shown\ncauses: 1 findings .*; 1 count/);
  // A second call gives the same.
  assert.match(cj(['recount', '--out', out]).out, /2 shown\ncauses: 1 findings .*; 1 count/);
  cj(['total', '--out', out]);
  assert.equal(json(join(out, 'scorecard.json')).angles.works.lines.defects.points, 20); // two P2 with one cause: 25 − 5
});

test('defects-again: only the reviewers, the reproducers and the merger run again, and every other result stays', (t) => {
  const out = scored(t);
  if (!out) return;
  cj(['check-evidence', '--out', out]);
  cj(['total', '--out', out]);
  const first = json(join(out, 'scorecard.json'));
  const r = cj(['defects-again', '--out', out]);
  assert.equal(r.code, 0, r.err);
  assert.match(r.out, /mode: project\ndefects again: removed 2 result files/);
  for (const gone of ['agents/reviewer-root.yaml', 'agents/reproducer-root.yaml', 'evidence.json', 'evidence/defects', 'scorecard.json', 'scorecard.md']) assert.ok(!existsSync(join(out, gone)), `${gone} is still there`);
  for (const kept of ['agents/judge-root-1.yaml', 'agents/docs-judge.yaml', 'breaks.json', 'runs.json']) assert.ok(existsSync(join(out, kept)), `${kept} is gone`);
  // The plan of this mode: the reviewers, one for each slice of the code, and no other agent.
  assert.match(cj(['plan', '--out', out, '--only', 'reviewer']).out, /^code-judge:reviewer \| \S+ unit=slice-1\n?$/);
  assert.match(cj(['plan', '--out', out, '--only', 'cook']).err, /the plan has no agent `cook`/);
  // The new reviewer finds two defects, and the reproducer shows both: 25 × (1 − 15 ÷ 25) = 10. It was 20.
  put(join(out, 'agents', 'reviewer-slice-1.yaml'), { unit: '.', findings: [{ id: 'S1-1', severity: 'P1', title: 'a new defect', file: 'src/a.ts', line: 4 }, { id: 'S1-2', severity: 'P2', title: 'one more', file: 'src/b.ts', line: 2 }] });
  assert.match(cj(['check-evidence', '--out', out]).out, /SHOW: slice-1/);
  for (const id of ['S1-1', 'S1-2']) put(join(out, 'evidence', 'defects', `${id}.txt`), 'seen');
  put(join(out, 'agents', 'reproducer-slice-1.yaml'), { findings: [{ id: 'S1-1', shown: true, evidence: 'evidence/defects/S1-1.txt' }, { id: 'S1-2', shown: true, evidence: 'evidence/defects/S1-2.txt' }] });
  assert.match(cj(['check-evidence', '--out', out]).out, /findings: 2 with a real place, 2 shown\nMERGE: merger/);
  put(join(out, 'agents', 'merger.yaml'), { groups: [] });
  cj(['check-evidence', '--out', out]);
  const total = cj(['total', '--out', out]);
  assert.equal(total.code, 0, total.err);
  const card = json(join(out, 'scorecard.json'));
  assert.equal(first.angles.works.lines.defects.points, 20);
  assert.equal(card.angles.works.lines.defects.points, 10);
  // Every angle that the defects are not part of is the same number as before.
  for (const angle of ['code', 'tests', 'docs', 'ship']) assert.equal(card.angles[angle].score, first.angles[angle].score, angle);
  assert.equal(card.angles.works.lines.runs.points, first.angles.works.lines.runs.points);
  assert.ok(card.notes.some((n) => /the reviewers, the reproducers and the merger ran again on \d{4}-\d{2}-\d{2} with plugin/.test(n)));
  assert.equal(card.versions.defectsAgain.rubric, 2);
  assert.match(total.out, /defects part: plugin \d+\.\d+\.\d+, \d{4}-\d{2}-\d{2}/);
  // A run with no copy of the code cannot get new reviewers.
  rmSync(join(out, 'blind'), { recursive: true });
  assert.match(cj(['defects-again', '--out', out]).err, /blind is missing: `defects-again` needs a run folder with its copies of the code/);
});

test('two reviewers give the same id: each finding keeps its own proof, and both count', (t) => {
  const out = scored(t);
  if (!out) return;
  // The reviewer of the contracts also writes ROO-1, for another defect at another place.
  put(join(out, 'agents', 'reviewer-contracts.yaml'), { unit: '.', findings: [{ id: 'ROO-1', severity: 'P1', title: 'another defect with the same id', file: 'src/b.ts', line: 2 }] });
  put(join(out, 'agents', 'reproducer-contracts.yaml'), { findings: [{ id: 'ROO-1', shown: true, how: 'ran it', evidence: 'evidence/defects/ROO-1.txt' }] });
  assert.match(cj(['check-evidence', '--out', out]).out, /findings: 3 with a real place, 2 shown\n/);
  const checked = json(join(out, 'evidence.json'));
  assert.deepEqual(checked.shown.map((s) => [s.id, s.severity, s.title]).sort(), [['ROO-1@contracts', 'P1', 'another defect with the same id'], ['ROO-1@root', 'P2', 'a shown defect']]);
  // Both wrote one evidence file, so the merger gets no file for them.
  assert.match(cj(['show', 'merger', '--out', out]).out, /- ROO-1@root \[P2\] .* → no evidence file of its own/);
  // The reproducer of one reviewer gets its own findings, under the new ids.
  assert.match(cj(['show', 'reproducer', '--out', out, 'unit=contracts']).out, /- ROO-1@contracts \[P1\] another defect with the same id/);
  cj(['total', '--out', out]);
  assert.equal(json(join(out, 'scorecard.json')).angles.works.lines.defects.points, 10); // 25 − 10 − 5
});

test('a flaky test takes 20 points, and a project with no tests gets 0', (t) => {
  const out = scored(t);
  if (!out) return;
  const runs = json(join(out, 'runs.json'));
  put(join(out, 'runs.json'), { ...runs, flaky: ['npm test'] });
  cj(['check-evidence', '--out', out]);
  cj(['total', '--out', out]);
  assert.equal(json(join(out, 'scorecard.json')).angles.tests.score, 50);
  put(join(out, 'breaks.json'), { status: 'no-tests', caught: 0, valid: 0, results: [] });
  cj(['total', '--out', out]);
  assert.equal(json(join(out, 'scorecard.json')).angles.tests.score, 0);
});

test('a product that does not start gets 0 for Defects', (t) => {
  const out = scored(t);
  if (!out) return;
  const runs = json(join(out, 'runs.json'));
  put(join(out, 'runs.json'), { ...runs, checks: { ...runs.checks, start: { status: 'fail', note: 'two starts failed' } } });
  cj(['check-evidence', '--out', out]);
  cj(['total', '--out', out]);
  const card = json(join(out, 'scorecard.json'));
  assert.equal(card.angles.works.lines.defects.points, 0);
  assert.equal(card.angles.works.lines.runs.points, 12); // four of five checks
});

test('docs: a command that acts on a cluster is never run', () => {
  const out = prepared(join(FIXTURES, 'known-ts'));
  put(join(out, 'agents', 'docs-judge.yaml'), { commands: { install: null, start: { cmd: 'kubectl apply -k deploy/', file: 'README.md', line: 3 }, test: { cmd: 'echo tested', file: 'README.md', line: 5 } }, lines: {} });
  const r = cj(['docs', '--out', out]);
  assert.equal(r.code, 0, r.err);
  const start = json(join(out, 'docs.json')).start;
  assert.deepEqual([start.start.status, start.test.status], ['n/a', 'pass']);
  assert.match(start.start.note, /not run/);
});

test('the clean copy is a git repo with one commit, as a person gets it from a clone', () => {
  const out = prepared(join(FIXTURES, 'known-ts'));
  const git = (args) => spawnSync('git', ['-C', join(out, 'clean'), ...args], { encoding: 'utf8' });
  assert.equal(git(['rev-list', '--count', 'HEAD']).stdout.trim(), '1');
  assert.equal(git(['status', '--porcelain']).stdout.trim(), '');
});

test('an angle whose agents did not run is n/a, and the scorecard says that it is not complete', (t) => {
  const out = prepared(join(FIXTURES, 'known-ts'));
  const r = cj(['total', '--out', out]);
  assert.equal(r.code, 0, r.err);
  const card = json(join(out, 'scorecard.json'));
  assert.equal(card.angles.code.score, null);
  assert.ok(card.partial.includes('code') && card.partial.includes('works'));
  assert.match(r.out, /Not complete/);
});
