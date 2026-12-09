# code-judge · r7-plain-start

**Not complete: Works, Tests did not run in full. The total is not final.**

**Total 70.4 / 100** · task mode · task songthrush-r7 · commit ffec5cedd0ee · 2026-12-09

| Angle | Score | Weight | Counts | Lines |
|:--|--:|--:|:--|:--|
| Works | n/a | 35 | yes | asked n/a/60 · defects n/a/25 · runs n/a/15 |
| Code | 70.4 | 25 | yes | clean 15/20 · solid 12.7/20 · easy_to_read 10/20 · simple 15/20 · technologies 17.7/20 |
| Tests | n/a | 15 | yes | breaks n/a/100 |
| Docs | n/a | 15 | no | start n/a/25 · truth n/a/25 · architecture n/a/25 · history n/a/25 |
| Ship | n/a | 10 | no | present n/a/20 · builds n/a/20 · valid n/a/20 · safe n/a/20 · ci n/a/20 |

## Works
- asked: the checklist did not run
- defects: no reviewer ran
- runs: `code-judge runs` did not run

## Code
- unit . — unknown, generic, 106 lines, share 1%
  - clean: runs 4 4 4 → level 4
    - deploy/backup.sh:78 prune runs again here although backup() already calls prune at line 36
  - solid: runs 4 4 4 → level 4
    - deploy/backup.sh:83 one script does backup, prune, restore and the nightly scheduler
  - easy_to_read: runs 4 3 3 → level 3
    - deploy/restore-k8s.sh:12 one very long python one-liner that rewrites the job JSON is hard to follow
  - simple: runs 4 4 4 → level 4
    - deploy/restore-k8s.sh:11 builds a job by cloning the cronjob and patching its JSON, a roundabout way
  - technologies: runs 4 4 4 → level 4
    - deploy/restore-k8s.sh:12 python3 is used inside a shell script for JSON edits, outside the defined stack of scripts
- unit backend — api, python, 5619 lines, share 46%
  - clean: runs 4 4 4 → level 4
    - school/school_app/routes/office.py:3 date imported twice, as date and as Day
  - solid: runs 3 3 3 → level 3
    - school/school_app/routes/office.py:1 one 669-line router holds places, years, teachers, families, joining, timetable and concerts
  - easy_to_read: runs 3 3 3 → level 3
    - school/school_app/cli.py:77 332-line-class nested closures and deep nesting in build must be read twice
  - simple: runs 4 4 4 → level 4
    - school/school_app/cli.py:77 elaborate random sample-data generator with a planner class
  - technologies: runs 4 4 4 → level 4
    - school/school_app/cli.py:128 broad except Exception used for control flow
- unit web — ui, node, 6573 lines, share 53%
  - clean: runs 4 5 4 → level 4
    - src/pages/office/Money.tsx:100 list key is the array index
  - solid: runs 4 4 4 → level 4
    - src/pages/office/Money.tsx:1 one 523-line module holds invoicing, invoices, bank, payments, unpaid and refunds
  - easy_to_read: runs 4 4 4 → level 3 — cap: src/components/ApplicationForm.tsx:10 is 149 lines long; src/pages/office/Instruments.tsx:211 has cognitive complexity 26
    - src/pages/office/Money.tsx:126 term fallback logic with magic 45 days needs a second read
  - simple: runs 4 4 4 → level 4
    - src/lib/errors.ts:22 large bilingual message tables on a staff UI that is Czech only
  - technologies: runs 5 5 5 → level 5

## Tests
- breaks: `code-judge breaks` did not run
- coverage, no points: n/a
- kept up to date, no points: n/a (too few commits)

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
- task mode: Docs and Ship show, and they do not count
- the size cap of Simple is applied by `code-judge compare`, which sees the other results

## Versions
- plugin 0.2.0 · rubric 2 · model claude-sonnet-5-5
- tools: lizard 1.26.1, typescript 7.0.2, @types/node 26.6.11, @biomejs/biome 2.6.9, jscpd 5.4.3, c8 12.0.0
- test files: tests/ test/ __tests__/ e2e/ *.test.* *.spec.* test_*.py *_test.py conftest.py *_test.go
