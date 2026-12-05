// One score from the files of a run, with no agent: the tests write what the agents write. Every number of the
// scorecard is computed by hand here, and the script must give the same.
import assert from 'node:assert/strict';
import { spawnSync } from 'node:child_process';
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
