// The project's decision list: what later specs follow until a spec replaces it. A lasting decision stays in the spec
// that made it (requirements.yaml decisions[] → DEC-<feature>-S<n>; tasks.yaml design.decisions[] with lasting →
// DEC-<feature>-T<n>), or in specs/decisions-seed.yaml for a project with decisions from before spex (DEC-<spec>-<n>).
// The list is computed: accepted once its spec is closed, until a closed spec supersedes it. The close of the spec that
// supersedes writes `status: superseded` where the old one lives. Brief: docs/spex/decision-log.md at the repo root.
import assert from 'node:assert/strict';
import { existsSync, mkdirSync, writeFileSync } from 'node:fs';
import { join } from 'node:path';
import test from 'node:test';
import { parse } from 'yaml';
import { DIR, NAME, codes, commitAll, configure, edit, enter, forge, gitIn, makeRepo, ok, read, reviewing, spex, tempDir, worktreeOf } from './helpers.mjs';

const SPEC6 = 'specs/006-store';
const finding = (r, code) => r.json.findings.find((f) => f.code === code);
const yamlOf = (root, rel) => parse(read(root, rel), { schema: 'core' });

/** A spec closed before 007, with two lasting decisions of the analyst and one of the planner. */
function closedSpec(repo) {
  mkdirSync(join(repo, SPEC6), { recursive: true });
  writeFileSync(join(repo, SPEC6, 'spec.md'), '# 006 Keep tasks\n\n## Why\nTasks survive a restart.\n\n## What\n- a store for the tasks\n\n## Decisions\n- D1 Tasks are kept in one SQLite file. (by agent, high)\n  Why: one file is the whole backup.\n- D2 Every file the tool writes is UTF-8. (you, question 1)\n');
  writeFileSync(join(repo, SPEC6, 'status.yaml'), 'command: review\nstate: done\n');
  writeFileSync(
    join(repo, SPEC6, 'requirements.yaml'),
    `feature: "006"
slug: store
title: Keep tasks
goal: Tasks survive a restart of the CLI.
interfaces:
  - { id: cli, kind: cli }
decisions:
  - id: D1
    text: Tasks are kept in one SQLite file.
    why: one file is the whole backup.
    by: agent
    paths: [src/store/**]
  - id: D2
    text: Every file the tool writes is UTF-8.
    why: the readers open the files in Excel in Czech.
    by: you
    paths: ["**"]
requirements:
  - id: REQ-006-001
    type: event-driven
    text: When a user runs \`todo list\` after a restart, the CLI shall print the open tasks it had before the restart.
    scope: export
    applies_to: [cli]
    acceptance:
      - id: AC-1
        given: an open task "buy milk", and the CLI restarted
        when: the user runs \`todo list\`
        then: stdout has "buy milk" and the exit code is 0
    priority: must
    status: built
    source: spec#L4
`,
  );
  writeFileSync(
    join(repo, SPEC6, 'tasks.yaml'),
    `feature: "006"
approach: One store module behind TaskStore.
design:
  decisions:
    - id: D1
      text: A state file of the CLI is plain text, one value a line.
      why: a person reads it with cat.
      lasting: true
      paths: [src/*.txt]
    - id: D2
      text: The store opens the file once per command.
      why: no lock is needed.
tasks:
  - id: T01
    title: The store keeps tasks
    kind: story
    requirements: [REQ-006-001]
    paths: [src/store/TaskStore.ts]
    instructions: Keep the tasks in one file.
    done_when: The REQ-006-001 acceptance test passes.
    status: done
`,
  );
}

const SEED = [
  '# the decisions of Todo from before spex, checked by a person',
  'DEC-001-2  The CLI writes no file outside the folder it runs in — because a user runs it in a shared folder  (001, you)  # **',
  'DEC-001-3  Developer scripts live in scripts/  (001)  # scripts/**',
  '',
].join('\n');

function seedList(text = SEED) {
  const path = join(tempDir('spex-seed-'), 'decisions.txt');
  writeFileSync(path, text);
  return path;
}

/** Lasting decisions of 007, in its requirements.yaml (block YAML, the analyst's shape). */
const decide = (root, yaml) => edit(root, `${DIR}/requirements.yaml`, (s) => s.replace(/^requirements:$/m, `decisions:\n${yaml}requirements:`));
const D = (id, text, extra = '') => `  - id: ${id}\n    text: ${text}\n${extra}`;

test('the project list: every accepted decision of a closed spec and of the seed, one line each; never one of a spec that is not closed', () => {
  const repo = makeRepo('csv-export');
  closedSpec(repo);
  let r = ok(repo, 'seed-decisions', seedList());
  decide(repo, D('D1', 'The export streams rows to stdout.', '    why: a list may hold 100 000 tasks.\n    by: agent\n    paths: [src/cli/**]\n'));
  commitAll(repo, 'a closed spec, the seed, a decision of 007');

  r = ok(repo, 'show', DIR, '--decisions', '--project');
  assert.equal(
    r.json.text,
    [
      'DEC-001-2  The CLI writes no file outside the folder it runs in  (001, you)  # **',
      'DEC-001-3  Developer scripts live in scripts/  (001, agent)  # scripts/**',
      'DEC-006-S1  Tasks are kept in one SQLite file.  (006, agent)  # src/store/**',
      'DEC-006-S2  Every file the tool writes is UTF-8.  (006, you)  # **',
      'DEC-006-T1  A state file of the CLI is plain text, one value a line.  (006, agent)  # src/*.txt',
      '',
      `5 accepted decision(s). One in full: spex show ${DIR} <DEC-id>. A spec that changes one writes its own decision with supersedes: <DEC-id> and a why.`,
    ].join('\n'),
    'a planner decision with no lasting is no entry; the decision of 007 waits for its close',
  );
  assert.deepEqual(r.json.decisions.map((d) => [d.id, d.status, d.file]), [
    ['DEC-001-2', 'accepted', 'specs/decisions-seed.yaml'],
    ['DEC-001-3', 'accepted', 'specs/decisions-seed.yaml'],
    ['DEC-006-S1', 'accepted', `${SPEC6}/requirements.yaml`],
    ['DEC-006-S2', 'accepted', `${SPEC6}/requirements.yaml`],
    ['DEC-006-T1', 'accepted', `${SPEC6}/tasks.yaml`],
  ]);

  // one in full: the why, who, the paths, where it lives
  r = ok(repo, 'show', DIR, 'DEC-006-S2');
  assert.equal(r.json.text, `DEC-006-S2  Every file the tool writes is UTF-8.\n  why: the readers open the files in Excel in Czech.\n  by: you · accepted · spec 006 (${SPEC6})\n  paths: **\n  in: ${SPEC6}/requirements.yaml`);
  assert.ok(ok(repo, 'show', DIR, 'DEC-001-2').json.text.includes('  why: a user runs it in a shared folder\n  by: you · accepted · spec 001 (seeded)'));
  assert.ok(ok(repo, 'show', DIR, 'DEC-007-S1').json.text.includes('by: agent · open: its spec is not closed yet · spec 007'));
  r = spex(repo, 'show', DIR, 'DEC-099-S1');
  assert.equal(r.code, 2, r.stdout);
  assert.deepEqual(codes(r), ['DEC-UNKNOWN']);

  // --inherited no longer carries decisions: the lasting ones are in this list
  assert.ok(!spex(repo, 'show', DIR, '--inherited').json.text.includes('decisions:'));

  // past limits.decisions_bytes: a warning in the list and in check, never an error
  edit(repo, '.spex/config.yaml', (s) => s.replace('verify_minutes: 2}', 'verify_minutes: 2, decisions_bytes: 200}'));
  r = ok(repo, 'show', DIR, '--decisions', '--project');
  assert.equal(finding(r, 'DEC-LIST-SIZE').severity, 'warning');
  assert.ok(finding(r, 'DEC-LIST-SIZE').message.startsWith("the project's decision list is ") && finding(r, 'DEC-LIST-SIZE').message.endsWith('(5 decisions), above limits.decisions_bytes 200'), r.stdout);
  assert.ok(codes(spex(repo, 'check', DIR)).includes('DEC-LIST-SIZE'));
});

test('the check rules: a lasting decision says why, a supersede names an accepted decision and says why, and a task names only accepted ones', () => {
  const repo = makeRepo('csv-export');
  closedSpec(repo);
  decide(
    repo,
    [
      D('D1', 'The export streams rows to stdout.', '    by: agent\n    paths: [src/cli/**]\n'),
      D('D2', 'Tasks are kept in one JSON file for each list.', '    by: agent\n    paths: [src/store/**]\n    supersedes: DEC-006-S1\n'),
      D('D3', 'The export has no header row.', '    why: the readers import it.\n    by: you\n    paths: [src/cli/**]\n    supersedes: DEC-099-S1\n'),
      D('D4', 'The export sorts by date.', '    why: the readers asked.\n    by: you\n    paths: [src/cli/**]\n    supersedes: DEC-007-S1\n'),
    ].join(''),
  );
  edit(repo, `${DIR}/tasks.yaml`, (s) => s.replace('design: [D1]', 'design: [D1, DEC-006-S2, DEC-006-S9]'));
  let r = spex(repo, 'check', DIR);
  const of = (code) => r.json.findings.filter((f) => f.code === code).map((f) => `${f.severity} ${f.id ?? ''} ${f.message}`);
  assert.deepEqual(of('DEC-NO-WHY'), ['warning DEC-007-S1 DEC-007-S1 is a lasting decision with no why']);
  assert.deepEqual(of('DEC-SUPERSEDE-WHY'), ['error DEC-007-S2 DEC-007-S2 supersedes DEC-006-S1 and gives no why']);
  assert.deepEqual(of('DEC-UNKNOWN'), [
    'error DEC-007-S3 DEC-007-S3 supersedes DEC-099-S1, which is no decision of the project',
    'error DEC-007-S4 DEC-007-S4 supersedes DEC-007-S1, which is not accepted: its spec is not closed',
  ]);
  assert.deepEqual(of('TASK-DESIGN'), ['error T01 T01: design id DEC-006-S9 is no decision of the project'], 'DEC-006-S2 is accepted: a task may name it');
  assert.equal(r.code, 4);

  // the errors stop the end of plan, as any error of check does
  edit(repo, `${DIR}/tasks.yaml`, (s) => s.replace('design: [D1, DEC-006-S2, DEC-006-S9]', 'design: [D1, DEC-006-S2]'));
  commitAll(repo, 'a closed spec, and decisions of 007 with holes');
  ok(enter(repo), 'start', 'plan', DIR);
  r = spex(repo, 'end', 'plan', DIR);
  assert.notEqual(r.code, 0, r.stdout);
  assert.ok(['DEC-SUPERSEDE-WHY', 'DEC-UNKNOWN'].every((c) => codes(r).includes(c)), r.stdout);

  // the developer of the task gets the text and the why of the decision it names
  const wt = worktreeOf(repo);
  r = ok(repo, 'show', DIR, 'T01');
  assert.ok(r.json.text.includes('DEC-006-S2  Every file the tool writes is UTF-8. — because the readers open the files in Excel in Czech.  (006, you; a decision of the project: follow it)'), r.json.text);

  // a lasting decision of the planner needs paths
  edit(wt, `${DIR}/tasks.yaml`, (s) => s.replace('      why: The spec shows the spreadsheet grouped by list.', '      why: The spec shows the spreadsheet grouped by list.\n      lasting: true'));
  r = spex(repo, 'check', DIR);
  assert.ok(r.json.findings.some((f) => f.code === 'TASK-SCHEMA' && f.message.endsWith('missing field "paths"')), r.stdout);
});

test('the close: built marks each decision this spec supersedes, in the file that holds it, and names the lasting ones; later passes none of them on', () => {
  const s = reviewing((repo) => {
    closedSpec(repo);
    ok(repo, 'seed-decisions', seedList());
    decide(
      repo,
      [
        D('D1', 'Tasks are kept in one JSON file for each list.', '    why: a list is exported alone.\n    by: agent\n    paths: [src/store/**]\n    supersedes: DEC-006-S1\n'),
        D('D2', 'The CLI writes its export where the user says.', '    why: the readers keep exports in a shared folder.\n    by: you\n    paths: ["**"]\n    supersedes: DEC-001-2\n'),
        D('D3', 'The export streams rows to stdout.', '    why: a list may hold 100 000 tasks.\n    by: agent\n    paths: [src/cli/**]\n'),
      ].join(''),
    );
    // a note behind 007, so the close has a later note
    mkdirSync(join(repo, 'specs/008-restore'));
    writeFileSync(join(repo, 'specs/008-restore/spec.md'), '# 008 Restore\n\n## Why\nA backup is of no use without a restore.\n\n## What\n- `todo restore` reads a CSV export.\n');
  });
  const { repo, wt } = s;

  // the review reads the decisions that bind its diff (src/state.txt and the spec files), and no other
  let r = ok(repo, 'show', DIR, '--review');
  const head = '## decisions of the project that bind this diff (a change against one, with no decision of this spec that supersedes it, is a P1 finding)';
  assert.ok(r.json.text.includes(`${head}\n- DEC-001-2  The CLI writes no file outside the folder it runs in  (001, you)  # **\n- DEC-006-S2  Every file the tool writes is UTF-8.  (006, you)  # **\n- DEC-006-T1  A state file of the CLI is plain text, one value a line.  (006, agent)  # src/*.txt\n`), r.json.text);
  assert.deepEqual(r.json.decisions, ['DEC-001-2', 'DEC-006-S2', 'DEC-006-T1'], 'DEC-006-S1 binds src/store/**, which the diff does not touch');

  ok(repo, 'close', DIR, 'sync');
  r = ok(repo, 'close', DIR, 'later');
  assert.ok(r.json.text.includes("lasting, so no later line for them (every plan reads the project's decisions): DEC-007-S1, DEC-007-S2, DEC-007-S3"), r.json.text);
  ok(repo, 'close', DIR, 'prove');
  r = ok(repo, 'close', DIR, 'built');
  assert.ok(r.json.text.includes(`superseded: DEC-006-S1 by DEC-007-S1 (${SPEC6}/requirements.yaml), DEC-001-2 by DEC-007-S2 (specs/decisions-seed.yaml)`), r.json.text);
  assert.ok(
    r.json.text.includes(
      'lasting decisions, now read by every later plan (for the last reply, with who made each):\n- DEC-007-S1  Tasks are kept in one JSON file for each list.  (007, agent)  # src/store/**\n- DEC-007-S2  The CLI writes its export where the user says.  (007, you)  # **\n- DEC-007-S3  The export streams rows to stdout.  (007, agent)  # src/cli/**',
    ),
    r.json.text,
  );
  assert.deepEqual(r.json.superseded, [`DEC-006-S1 by DEC-007-S1 (${SPEC6}/requirements.yaml)`, 'DEC-001-2 by DEC-007-S2 (specs/decisions-seed.yaml)']);

  // in the file that holds each one, in the commit of the close: the text stays, the status changes
  const six = yamlOf(wt, `${SPEC6}/requirements.yaml`).decisions;
  assert.deepEqual([six[0].text, six[0].status, six[0].superseded_by, six[1].status], ['Tasks are kept in one SQLite file.', 'superseded', 'DEC-007-S1', undefined]);
  const seed = yamlOf(wt, 'specs/decisions-seed.yaml').decisions;
  assert.deepEqual([seed[0].id, seed[0].status, seed[0].superseded_by, seed[1].status], ['DEC-001-2', 'superseded', 'DEC-007-S2', undefined]);
  assert.equal(gitIn(wt, ['status', '--porcelain']).trim(), '', 'committed with the close');

  // the list now: the new ones in, the replaced ones out; one in full still shows a replaced one
  r = ok(repo, 'show', DIR, '--decisions', '--project');
  assert.deepEqual(r.json.decisions.map((d) => d.id), ['DEC-001-3', 'DEC-006-S2', 'DEC-006-T1', 'DEC-007-S1', 'DEC-007-S2', 'DEC-007-S3']);
  assert.ok(ok(repo, 'show', DIR, 'DEC-006-S1').json.text.includes('by: agent · superseded · spec 006'), 'one in full shows a superseded one too');
  assert.ok(ok(repo, 'show', DIR, 'DEC-006-S1').json.text.includes('  superseded by: DEC-007-S1'));
  // the spec that superseded checks clean: its target is superseded by its own decision
  assert.deepEqual(codes(spex(repo, 'check', DIR)).filter((c) => c.startsWith('DEC-')), []);
  // a second run finds the spec closed and changes nothing
  r = ok(repo, 'close', DIR, 'built');
  assert.ok(r.json.text.startsWith(`${DIR} is closed already on its branch`), r.json.text);
});

test('seed-decisions: once, from a list a person checked; every line is checked first, and the file is committed as the notes are', () => {
  const repo = makeRepo('csv-export');
  // every bad line is named, and nothing is written
  let r = spex(
    repo,
    'seed-decisions',
    seedList(['DEC-001-S2  An id with a letter  (001)  # **', 'DEC-001-3  No paths  (001)', 'DEC-002-1  The spec differs  (003)  # **', 'DEC-001-4  Twice here  (001)  # **', 'DEC-001-4  Twice here  (001)  # **'].join('\n')),
  );
  assert.equal(r.code, 4, r.stdout);
  assert.deepEqual(
    r.json.findings.map((f) => f.message.replace(/^.*decisions\.txt:/, '')),
    [
      '1: a seeded id has no letter: DEC-002-1 (S and T name the decisions of a spex spec)',
      '2: expected `DEC-002-1  <text>  (002)  # <paths>`, with two spaces between the parts',
      '3: the id names spec 002, the line names (003)',
      '5: DEC-001-4 is on the list twice',
    ],
  );
  assert.ok(!existsSync(join(repo, 'specs/decisions-seed.yaml')));

  // in a worktree it refuses before it writes: the seed is on the base branch
  r = spex(enter(repo), 'seed-decisions', seedList());
  assert.equal(r.code, 6, r.stdout);
  assert.deepEqual(codes(r), ['COMMIT-LEAVE']);

  // commit: false — written, and the files are named for the person to commit
  r = ok(repo, 'seed-decisions', seedList());
  assert.ok(r.json.text.startsWith('seeded 2 decision(s) in specs/decisions-seed.yaml: 1 by you, 1 by an agent.'), r.json.text);
  assert.deepEqual([r.json.seeded, r.json.committed, codes(r)], [['DEC-001-2', 'DEC-001-3'], false, ['COMMIT-YOURS']]);
  assert.deepEqual(yamlOf(repo, 'specs/decisions-seed.yaml').decisions, [
    { id: 'DEC-001-2', spec: '001', text: 'The CLI writes no file outside the folder it runs in', why: 'a user runs it in a shared folder', by: 'you', paths: ['**'] },
    { id: 'DEC-001-3', spec: '001', text: 'Developer scripts live in scripts/', by: 'agent', paths: ['scripts/**'] },
  ]);
  assert.ok(read(repo, 'specs/decisions-seed.yaml').startsWith('# The decisions this project had before spex, from a list a person checked.'));

  // once
  r = spex(repo, 'seed-decisions', seedList());
  assert.equal(r.code, 6, r.stdout);
  assert.deepEqual(codes(r), ['SEED-EXISTS']);

  // with commit: true it is committed on the base branch
  const other = makeRepo('csv-export');
  configure(other, 'commit: true');
  commitAll(other, 'commit: true');
  r = ok(other, 'seed-decisions', seedList(), '--message', 'specs: the decisions of Todo');
  assert.equal(r.json.committed, true);
  assert.equal(gitIn(other, ['log', '-1', '--format=%s']).trim(), 'specs: the decisions of Todo');

  // a hand edit that breaks the file is an error of check, with the way back
  edit(other, 'specs/decisions-seed.yaml', (s) => s.replace('    paths:\n      - scripts/**\n', ''));
  r = spex(other, 'check');
  assert.ok(codes(r).includes('SEED-SCHEMA') && finding(r, 'SEED-SCHEMA').fix.includes('git'), r.stdout);
});

test('through a remote and a squash merge: the seed is pushed, the close marks what 007 replaced, and the plan of 008 reads the list from the base branch', () => {
  const remote = tempDir('spex-remote-');
  gitIn(remote, ['init', '-q', '--bare', '-b', 'main']);
  const repo = makeRepo('csv-export');
  configure(repo, `commit: true\nclose: {cmd: "${forge()}"}`);
  commitAll(repo, 'the config');
  gitIn(repo, ['remote', 'add', 'origin', remote]);
  gitIn(repo, ['push', '-q', '-u', 'origin', 'main']);

  // the seed goes to the remote, as the notes do
  let r = ok(repo, 'seed-decisions', seedList());
  assert.deepEqual([r.json.committed, r.json.pushed], [true, true]);
  // 007 replaces one seeded decision and adds one of its own; a note waits behind it
  decide(repo, [D('D1', 'The CLI writes its export where the user says.', '    why: the readers keep exports in a shared folder.\n    by: you\n    paths: ["**"]\n    supersedes: DEC-001-2\n'), D('D2', 'The export streams rows to stdout.', '    why: a list may hold 100 000 tasks.\n    by: agent\n    paths: [src/cli/**]\n')].join(''));
  const words = join(tempDir('spex-words-'), 'words.md');
  writeFileSync(words, 'A restore command.\nIt reads a backup file.\n');
  ok(repo, 'new', 'restore', '--words', words);
  ok(repo, 'commit', '--message', 'specs: decisions of 007, and a note');

  const wt = worktreeOf(repo);
  ok(enter(repo), 'start', 'plan', DIR);
  ok(repo, 'end', 'plan', DIR);
  ok(enter(repo), 'start', 'implement', DIR);
  writeFileSync(join(wt, 'src/state.txt'), 'implemented\n');
  for (const t of ['T01', 'T02']) ok(repo, 'done', DIR, t);
  ok(repo, 'verify', DIR);
  ok(repo, 'end', 'implement', DIR);
  ok(enter(repo), 'start', 'review', DIR);
  for (const step of ['sync', 'later', 'prove', 'built', 'merge']) ok(repo, 'close', DIR, step);
  r = spex(repo, 'close', DIR, 'finish');
  assert.equal(r.code, 0, r.stdout);

  // the base branch, here and on the remote, has the mark in the seed
  const onRemote = parse(gitIn(repo, ['show', 'origin/main:specs/decisions-seed.yaml']), { schema: 'core' }).decisions;
  assert.deepEqual([onRemote[0].id, onRemote[0].status, onRemote[0].superseded_by], ['DEC-001-2', 'superseded', 'DEC-007-S1']);
  r = ok(repo, 'show', 'specs/008-restore', '--decisions', '--project');
  assert.deepEqual(r.json.decisions.map((d) => d.id), ['DEC-001-3', 'DEC-007-S1', 'DEC-007-S2']);

  // the worktree of 008 starts from the remote, and its plan reads the same list
  const wt8 = enter(repo, 'specs/008-restore');
  r = ok(wt8, 'show', 'specs/008-restore', '--decisions', '--project');
  assert.ok(r.json.text.startsWith('DEC-001-3  Developer scripts live in scripts/  (001, agent)  # scripts/**\nDEC-007-S1  The CLI writes its export where the user says.  (007, you)  # **\nDEC-007-S2  The export streams rows to stdout.  (007, agent)  # src/cli/**\n'), r.json.text);
  assert.equal(NAME, '007-csv-export');
});
