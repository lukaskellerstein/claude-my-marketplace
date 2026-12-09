# code-judge · r7-spex-lean-start

**Not complete: Works, Tests did not run in full. The total is not final.**

**Total 68.8 / 100** · task mode · task songthrush-r7 · commit c688e881a916 · 2026-12-09

| Angle | Score | Weight | Counts | Lines |
|:--|--:|--:|:--|:--|
| Works | n/a | 35 | yes | asked n/a/60 · defects n/a/25 · runs n/a/15 |
| Code | 68.8 | 25 | yes | clean 15/20 · solid 11.2/20 · easy_to_read 11.2/20 · simple 15.1/20 · technologies 16.2/20 |
| Tests | n/a | 15 | yes | breaks n/a/100 |
| Docs | n/a | 15 | no | start n/a/25 · truth n/a/25 · architecture n/a/25 · history n/a/25 |
| Ship | n/a | 10 | no | present n/a/20 · builds n/a/20 · valid n/a/20 · safe n/a/20 · ci n/a/20 |

## Works
- asked: the checklist did not run
- defects: no reviewer ran
- runs: `code-judge runs` did not run

## Code
- unit . — unknown, generic, 124 lines, share 1%
  - clean: runs 4 4 4 → level 4
    - scripts/restore.sh:12 the service list is repeated here and in backup.sh; the shebangs mix sh and bash
  - solid: runs 4 5 4 → level 4
    - backup/backup.sh:77 one script does the nightly loop, the dump, the prune and the restore
  - easy_to_read: runs 4 4 4 → level 4
    - backup/backup.sh:15 eval with a built variable name needs a second read
  - simple: runs 5 4 5 → level 5
  - technologies: runs 5 4 5 → level 5
- unit backend — api, python, 7096 lines, share 75%
  - clean: runs 4 4 4 → level 4
    - school/sample.py:125 load_teachers is a long branchy sample loader
  - solid: runs 3 4 3 → level 3
    - billing/invoicing.py:36 module-level mutable hook list that payments appends to, a hidden two-way dependency between invoicing and payments
  - easy_to_read: runs 4 4 3 → level 3 — cap: billing/migrations/billing_0003.py:10 is 234 lines long; school/sample.py:125 has complexity 22; school/timetable.py:368 has cognitive complexity 38
    - school/timetable.py:368 deeply nested loop with five levels needs a second read
  - simple: runs 4 4 4 → level 4
    - billing/invoicing.py:269 branching on database dialect to support sqlite besides PostgreSQL adds a path the task did not ask for
  - technologies: runs 4 4 4 → level 4
    - billing/invoicing.py:269 sqlite used as a second database next to the defined PostgreSQL
- unit web — ui, node, 2210 lines, share 23%
  - clean: runs 4 4 4 → level 4
    - src/staff/Timetable.tsx:67 staff screens hardcode Czech strings while App and parent screens use t() keys: two styles
  - solid: runs 4 4 4 → level 4
    - src/staff/Timetable.tsx:48 Timetable does week view, lesson detail, placement, groups and slot list in one component
  - easy_to_read: runs 4 4 4 → level 4
    - src/staff/Timetable.tsx:114 dense inline field filtering and mapping needs a second read
  - simple: runs 4 5 4 → level 4
    - src/ui.tsx:25 error text resolved by probing parent. and staff. keys in the locale file
  - technologies: runs 5 4 5 → level 5

## Tests
- breaks: `code-judge breaks` did not run
- coverage, no points: n/a
- kept up to date, no points: 91% of 22 commits that change code also change a test

## Docs
- start: the commands of the docs did not run
- truth: the docs judge gave no level with evidence
- architecture: the docs judge gave no level with evidence
- history: the docs judge gave no level with evidence

## Ship
- present: `code-judge ship` did not run
- builds: `code-judge ship` did not run
- valid: `code-judge ship` did not run
- safe: `code-judge ship` did not run
- ci: `code-judge ship` did not run

## Skipped and notes
- unit .: the signs for its kind disagree, so the kind is unknown
- 1 lines named a tool or an id of a tool; the blind copy hides the name
- task mode: Docs and Ship show, and they do not count
- the size cap of Simple is applied by `code-judge compare`, which sees the other results

## Versions
- plugin 0.2.0 · rubric 2 · model claude-sonnet-5-5
- tools: lizard 1.26.1, typescript 7.0.2, @types/node 26.6.11, @biomejs/biome 2.6.9, jscpd 5.4.3, c8 12.0.0
- test files: tests/ test/ __tests__/ e2e/ *.test.* *.spec.* test_*.py *_test.py conftest.py *_test.go
