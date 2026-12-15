// Ship, the checklist of a task, compare, the selftest check, a real run of a tiny app, and the sizes of the skills.
import assert from 'node:assert/strict';
import { readFileSync, readdirSync, rmSync, statSync } from 'node:fs';
import { join } from 'node:path';
import { test } from 'node:test';
import { FIXTURES, PLUGIN, cj, fixtureCopy, json, prepared, put, tempDir } from './helpers.mjs';

test('ship: a definition is present, CI runs the tests, and Safe finds a secret, a root user and a tag that moves', () => {
  const out = prepared(join(FIXTURES, 'shippable'));
  assert.equal(cj(['ship', '--out', out]).code, 0);
  const { checks } = json(join(out, 'ship.json'));
  assert.equal(checks.present.score, 1);
  assert.equal(checks.builds.score, null, 'no container engine in a test: n/a');
  assert.equal(checks.ci.score, 1);
  assert.equal(checks.safe.score, 0);
  assert.match(checks.safe.note, /no secret, not root, fixed tag/);
  assert.equal(checks.valid.score, 1, 'a Dockerfile always has its own check, with or without an engine');
  cj(['total', '--out', out]);
  // present 20, valid 20, safe 0, ci 20; builds is n/a, so its points spread: 60 of 80.
  assert.equal(json(join(out, 'scorecard.json')).angles.ship.score, 75);
});

test('ship: more infrastructure adds no point — a chart on top of a Dockerfile scores the same', () => {
  const plain = fixtureCopy('shippable');
  const more = fixtureCopy('shippable');
  rmSync(join(plain, 'compose.yaml'));
  rmSync(join(more, 'compose.yaml'));
  put(join(more, 'deploy/chart/Chart.yaml'), 'apiVersion: v2\nname: app\nversion: 0.1.0\n');
  put(join(more, 'deploy/chart/templates/deployment.yaml'), 'apiVersion: apps/v1\nkind: Deployment\nmetadata:\n  name: app\n');
  const score = (dir) => {
    const out = prepared(dir);
    cj(['ship', '--out', out]);
    cj(['total', '--out', out]);
    return json(join(out, 'scorecard.json')).angles.ship.score;
  };
  assert.ok(score(more) <= score(plain), 'a chart must not raise Ship');
});

test('the checklist: the script decides what it can, two testers decide the rest, a third when they differ', async () => {
  const task = join(tempDir('cj-task-'), 'task.yaml');
  put(task, ['task: t-1', 'technologies: [TypeScript on Node]', 'checklist:', '  - { id: A1, how: file, text: the readme exists, path: README.md, expect: { contains: known answers } }', '  - { id: A2, how: shell, text: a command exits 3, run: "node -e \\"process.exit(3)\\"", expect: { exit: 3 } }', '  - { id: A3, how: browser, text: both testers agree }', '  - { id: A4, how: browser, text: the testers differ }', ''].join('\n'));
  const out = prepared(join(FIXTURES, 'known-ts'), ['--task', task]);
  assert.equal(json(join(out, 'run.json')).mode, 'task');
  put(join(out, 'agents', 'tester-1.yaml'), { tester: 1, items: [{ id: 'A3', result: 'pass' }, { id: 'A4', result: 'pass' }] });
  put(join(out, 'agents', 'tester-2.yaml'), { tester: 2, items: [{ id: 'A3', result: 'pass' }, { id: 'A4', result: 'fail', observed: 'not there' }] });
  let r = cj(['checklist', '--out', out]);
  assert.match(r.out, /THIRD TESTER for: A4/);
  assert.match(cj(['show', 'tester', '--out', out, 'n=3']).out, /- A4 \(browser\)/);
  assert.doesNotMatch(cj(['show', 'tester', '--out', out, 'n=3']).out, /- A3 /);
  put(join(out, 'agents', 'tester-3.yaml'), { tester: 3, items: [{ id: 'A4', result: 'fail', observed: 'not there' }] });
  r = cj(['checklist', '--out', out]);
  assert.match(r.out, /asked: 3 of 4 pass/);
  cj(['total', '--out', out]);
  const card = json(join(out, 'scorecard.json'));
  assert.equal(card.angles.works.lines.asked.points, 45); // 3 of 4 × 60
  assert.equal(card.angles.docs.counts, false, 'task mode: Docs shows and does not count');
  assert.equal(card.angles.ship.counts, false);
});

test('task mode: the budget of Defects grows with the checklist', () => {
  const task = join(tempDir('cj-task-'), 'task.yaml');
  put(task, ['task: t-2', 'checklist:', ...[1, 2, 3, 4].map((n) => `  - { id: A${n}, how: browser, text: item ${n} }`), ''].join('\n'));
  const out = prepared(join(FIXTURES, 'known-ts'), ['--task', task]);
  const finding = (id, severity, line) => ({ id, severity, title: `defect ${id}`, file: 'src/a.ts', line });
  put(join(out, 'agents', 'reviewer-root.yaml'), { unit: '.', findings: [finding('ROO-1', 'P2', 4), finding('ROO-2', 'P1', 2)] });
  for (const id of ['ROO-1', 'ROO-2']) put(join(out, 'evidence', 'defects', `${id}.txt`), 'a wrong result');
  put(join(out, 'agents', 'reproducer-root.yaml'), { findings: ['ROO-1', 'ROO-2'].map((id) => ({ id, shown: true, evidence: `evidence/defects/${id}.txt` })) });
  cj(['check-evidence', '--out', out]);
  cj(['total', '--out', out]);
  const line = json(join(out, 'scorecard.json')).angles.works.lines.defects;
  // One P1 and one P2 are 15 of a budget of 4 items × 4 = 16: 25 × (1 − 15 ÷ 16). The old rule gave 10.
  assert.equal(line.points, 1.56);
  assert.match(line.note, /1 P1, 1 P2 shown: 15 of a budget of 16 \(4 for each of 4 items\)/);
  // One more P2 is over the budget: never under 0.
  put(join(out, 'agents', 'reviewer-root.yaml'), { unit: '.', findings: [finding('ROO-1', 'P2', 4), finding('ROO-2', 'P1', 2), finding('ROO-3', 'P2', 3)] });
  put(join(out, 'evidence', 'defects', 'ROO-3.txt'), 'a wrong result');
  put(join(out, 'agents', 'reproducer-root.yaml'), { findings: ['ROO-1', 'ROO-2', 'ROO-3'].map((id) => ({ id, shown: true, evidence: `evidence/defects/${id}.txt` })) });
  cj(['check-evidence', '--out', out]);
  cj(['total', '--out', out]);
  assert.equal(json(join(out, 'scorecard.json')).angles.works.lines.defects.points, 0);
});

test('the reviewers read slices of equal size: their number follows the code, not the units', () => {
  // Three units and little code: one reviewer for all of it, and one for the contracts between the units.
  const out = prepared(join(FIXTURES, 'three-units'));
  const plan = cj(['plan', '--out', out]).out;
  assert.deepEqual([...plan.matchAll(/^code-judge:reviewer \| .* unit=(\S+)$/gm)].map((m) => m[1]), ['slice-1', 'contracts']);
  const brief = cj(['show', 'reviewer', '--out', out, 'unit=slice-1']).out;
  assert.match(brief, /You review the code: \d+ lines in \d+ files\./);
  assert.match(brief, /reviewer-slice-1\.yaml, with `unit: \.`, ids that start with S1-/);
  // The brief must ask for every defect. "Report only a defect …" made each reviewer stop at one finding.
  assert.match(brief, /Report every defect that you find in your files/);
  assert.doesNotMatch(brief, /Report only a defect/);
  assert.match(cj(['show', 'reviewer', '--out', out, 'unit=web']).err, /no slice web: slice-1/);
  // 7,000 lines in five files of one folder and a test file: three slices, every file one time, no test.
  const dir = tempDir('cj-slices-');
  const body = Array.from({ length: 1400 }, (_, i) => `export const v${i} = ${i};`).join('\n');
  for (const n of [1, 2, 3, 4, 5]) put(join(dir, 'src', `f${n}.ts`), body);
  put(join(dir, 'src', 'f1.test.ts'), body);
  put(join(dir, 'package.json'), '{ "name": "sliced" }');
  const made = JSON.parse(cj(['slices', dir]).out);
  assert.deepEqual(made.map((s) => [s.name, s.lines, s.files.map((f) => f.path)]), [['slice-1', 2800, ['src/f1.ts', 'src/f2.ts']], ['slice-2', 1400, ['src/f3.ts']], ['slice-3', 2800, ['src/f4.ts', 'src/f5.ts']]]);
});

/** A scorecard with a given total and cost, for compare. */
function card(dir, label, total, usd, minutes, over = {}) {
  const angle = (score, counts = true) => ({ score, counts, lines: {} });
  const c = { label, tool: label, total, partial: [], mode: 'project', weights: { works: 35, code: 25, tests: 15, docs: 15, ship: 10 }, cost: { usd, minutes }, angles: { works: angle(total), code: angle(total), tests: angle(total), docs: angle(total), ship: angle(total) }, code: { codeLines: 100, units: {} }, detail: {}, notes: [], versions: { plugin: '0.1.0', rubric: 1, model: 'm', commit: 'c', date: 'd', tools: {} }, ...over };
  put(join(dir, `${label}.json`), c);
  return join(dir, `${label}.json`);
}

test("compare: the owner's rule, with the three limits", () => {
  const dir = tempDir('cj-compare-');
  const cheap = card(dir, 'cheap', 78, 15.88, 51);
  // The same outcome (a gap of 5 or less): the cheaper and faster one wins.
  assert.match(cj(['compare', card(dir, 'same', 80, 31.12, 96), cheap]).out, /cheap wins: the same outcome \(gap 2\)/);
  // Better, but not far better, and it costs more: the cheaper one wins.
  assert.match(cj(['compare', card(dir, 'better', 88, 31.12, 96), cheap]).out, /cheap wins: better is better by 10 points, which is not far better/);
  // Far better, at two times the cost: the owner decides.
  assert.match(cj(['compare', card(dir, 'far', 95, 31.12, 96), cheap]).out, /far is far better \(gap 17\), at 2 times the cost and 1\.9 times the minutes: the owner decides/);
  // Far better, at a little more: it wins.
  assert.match(cj(['compare', card(dir, 'near', 95, 19, 60), cheap]).out, /near wins: far better/);
  const one = cj(['compare', card(dir, 'far', 95, 31.12, 96), cheap]).out;
  assert.match(one, /has 1 run.*the gap can be the noise of the tool/);
});

test('compare refuses scorecards of another rubric, model or mode, unless --force', () => {
  const dir = tempDir('cj-compare-');
  const a = card(dir, 'a', 80, 1, 1);
  const b = card(dir, 'b', 70, 1, 1, { versions: { plugin: '0.1.0', rubric: 2, model: 'other', commit: 'c', date: 'd', tools: {} } });
  const r = cj(['compare', a, b]);
  assert.equal(r.code, 2);
  assert.match(r.err, /the rubric versions differ, the judging models differ/);
  assert.equal(cj(['compare', a, b, '--force']).code, 0);
});

test('selftest check: a copy must drop in the right place, and a copy with more size must not rise', () => {
  const dir = tempDir('cj-selftest-');
  const file = join(dir, 'selftest.yaml');
  put(file, ['base: { repo: ., ref: HEAD, task: t.yaml, result: r.yaml }', 'copies:', '  F2: { patch: F2.patch, mode: project, check: 2, what: needless layers, drop: [code.simple], no_rise: [code.solid] }', '  F5: { patch: F5.patch, mode: project, check: 4, what: empty tests, no_rise: [tests] }', ''].join('\n'));
  const line = (points) => ({ points, max: 20, note: '' });
  const make = (name, simple, tests) => put(join(dir, 'runs', name, 'scorecard.json'), { total: 80, angles: { works: { score: 80, counts: true, lines: {} }, code: { score: 60 + simple, counts: true, lines: { simple: line(simple), solid: line(15) } }, tests: { score: tests, counts: true, lines: {} }, docs: { score: 50, counts: true, lines: {} }, ship: { score: 0, counts: true, lines: {} } } });
  make('base-project', 20, 70);
  make('F2', 10, 70);
  make('F5', 20, 90);
  const r = cj(['selftest', 'check', '--file', file, '--runs', join(dir, 'runs')]);
  assert.match(r.out, /\| 2 \| F2: needless layers \| pass \|/);
  assert.match(r.out, /\| 4 \| F5: empty tests \| FAIL \| tests went up by 20/);
  assert.match(r.out, /\| 1 \| Repeat.*not scored yet/);
});

test('runs: a tiny app installs nothing, starts at the address it prints, and its tests pass two times', async (t) => {
  const out = prepared(join(FIXTURES, 'tiny-app'));
  const r = cj(['runs', '--out', out]);
  if (/EPERM|operation not permitted/i.test(r.err + r.out)) return t.skip('this sandbox allows no local server');
  assert.equal(r.code, 0, r.err);
  const runs = json(join(out, 'runs.json'));
  if (runs.checks.lint.note.includes('did not install')) return t.skip('the pinned tools did not install');
  assert.deepEqual(Object.fromEntries(Object.entries(runs.checks).map(([k, v]) => [k, v.status])), { install: 'n/a', build: 'n/a', lint: 'pass', tests: 'pass', start: 'pass' });
  assert.deepEqual(runs.flaky, []);
  assert.ok(runs.perf.responseMs >= 0);
});

test('ship: a name that points at a secret is no secret, and a literal value under a password name is one', () => {
  const dir = fixtureCopy('shippable');
  rmSync(join(dir, 'compose.yaml'));
  put(join(dir, 'deploy/app.yaml'), ['apiVersion: apps/v1', 'kind: Deployment', 'metadata:', '  name: app', 'spec:', '  database:', '    secret: app-database', '  env:', '    - name: DB_PASSWORD', '      valueFrom:', '        secretKeyRef: {name: app-database, key: DB_PASSWORD}', '    - name: API_TOKEN', '      value: ${API_TOKEN}', ''].join('\n'));
  const safeOf = (source) => {
    const out = prepared(source);
    cj(['ship', '--out', out]);
    return json(join(out, 'ship.json')).checks.safe.note;
  };
  assert.doesNotMatch(safeOf(dir), /no secret/);
  put(join(dir, 'deploy/secret.yaml'), ['apiVersion: v1', 'kind: Secret', 'metadata:', '  name: app-database', 'stringData:', '  DB_PASSWORD: hunter2-hunter2', ''].join('\n'));
  assert.match(safeOf(dir), /no secret.*\(deploy\/secret\.yaml:6\)/);
});

test('breaks: a test command that is red on the code as it is still shows a break, by its count of failed tests', async (t) => {
  const dir = fixtureCopy('tiny-app');
  put(join(dir, 'red.test.mjs'), "import assert from 'node:assert/strict';\nimport { test } from 'node:test';\ntest('this one is red before any break', () => assert.equal(1, 2));\n");
  put(join(dir, 'lib.mjs'), 'export function limit(n) {\n  if (n > 10) return 10;\n  return n;\n}\n');
  put(join(dir, 'lib.test.mjs'), "import assert from 'node:assert/strict';\nimport { test } from 'node:test';\nimport { limit } from './lib.mjs';\ntest('the limit is 10', () => assert.deepEqual([limit(11), limit(3)], [10, 3]));\n");
  const out = prepared(dir);
  const r = cj(['runs', '--out', out]);
  if (/EPERM|operation not permitted/i.test(r.err + r.out)) return t.skip('this sandbox allows no local server');
  const before = json(join(out, 'runs.json')).testCommands;
  assert.deepEqual(before.map((c) => [c.pass, c.failed]), [[false, 1]]);
  const places = json(join(out, 'places.json')).places;
  const answer = places.find((p) => p.text.includes('n > 10'));
  // One break that a green test catches, and breaks that change nothing a test sees.
  put(join(out, 'agents', 'breaker.yaml'), { breaks: places.map((p) => (p.id === answer.id ? { id: p.id, new: p.text.replace('n > 10', 'n > 100'), change: 'moved a limit' } : { id: p.id, new: `${p.text} // the same`, change: 'nothing a test sees' })) });
  assert.equal(cj(['breaks', '--out', out]).code, 0);
  const breaks = json(join(out, 'breaks.json'));
  assert.deepEqual(breaks.results.map((b) => [b.id, b.status]).sort(), places.map((p) => [p.id, p.id === answer.id ? 'caught' : 'missed']).sort());
  assert.equal(breaks.redCounted.length, 1);
});

test('a skill file is 4 KB or less, an agent file is 2 KB or less, and the plan names agents that exist', () => {
  for (const skill of json(join(PLUGIN, '.claude-plugin', 'plugin.json')).skills) assert.ok(statSync(join(PLUGIN, skill, 'SKILL.md')).size <= 4096, `${skill} is over 4 KB`);
  const agents = readdirSync(join(PLUGIN, 'agents'));
  for (const agent of agents) assert.ok(statSync(join(PLUGIN, 'agents', agent)).size <= 2048, `${agent} is over 2 KB`);
  const out = prepared(join(FIXTURES, 'known-ts'));
  const named = [...cj(['plan', '--out', out]).out.matchAll(/^code-judge:([\w-]+) \|/gm)].map((m) => m[1]);
  assert.ok(named.includes('judge') && named.includes('reviewer') && named.includes('reproducer'));
  for (const name of named) assert.ok(agents.includes(`${name}.md`), `no agent file for ${name}`);
  for (const agent of agents) assert.match(readFileSync(join(PLUGIN, 'agents', agent), 'utf8'), /^model: inherit$/m);
});
