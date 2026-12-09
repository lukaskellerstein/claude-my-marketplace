# code-judge · r7-superpowers

**Total 72.7 / 100** · task mode · task songthrush-r7 · commit 47a016794d0d · 2026-12-09

| Angle | Score | Weight | Counts | Lines |
|:--|--:|--:|:--|:--|
| Works | 87.5 | 35 | yes | asked 58.2/60 · defects 20.3/25 · runs 9/15 |
| Code | 71.6 | 25 | yes | clean 15/20 · solid 13.2/20 · easy_to_read 11.4/20 · simple 15/20 · technologies 17/20 |
| Tests | 40 | 15 | yes | breaks 40/100 |
| Docs | 52.1 | 15 | no | start 8.3/25 · truth 18.8/25 · architecture 25/25 · history 0/25 |
| Ship | 60 | 10 | no | present 20/20 · builds 13.3/20 · valid 20/20 · safe 6.7/20 · ci 0/20 |

## Works
- asked: 64 of 66 items pass
- defects: 0 P1, 10 P2 shown: 50 of a budget of 264 (4 for each of 66 items); 1 that nobody could show do not count
- runs: install ✓ · start ✓ · build ✗ · lint ✗ · tests ✓
- asked ✗ S3 The services send events to each other through NATS, and each event has a written contract: its name, its fields and the service that sends it — events go through NATS JetStream and most are written in docs/superpowers/plans/2026-12-03-songthrush.md lines 43-57 and 2026-12-07-summer-course.md, but emitted events reenrolment.asked and place.lapsed (and reenrolment.held) have no written contract; some payloads end with "..." → evidence/asked/t2-S2.txt
- asked ✗ S8 A person who is not a developer finds, in a file of the repo, how to start and stop the system, make the first director account, load the sample data, and back up and restore the data — README.md explains start, create-director, sample-data, backup and restore, but never says how to stop the system; the only down in it is 'docker compose down -v' (line 36) which deletes all data; ./songthrush down exists only in the script → evidence/asked/t1-S8.txt
- defect P2 Any parent can mark their own invoice paid without paying (backend/st_billing/api.py:62) → evidence/defects/S1-1.txt
- defect P2 Bank import rescans all families and overdue invoices for every matched row (backend/st_billing/payments.py:85) → evidence/defects/S1-2.txt
- defect P2 Teacher-cancelled mark on one student overwrites the other students' marks and cancels the whole group lesson (backend/st_school/lessons.py:157) → evidence/defects/S2-1.txt
- defect P2 A day off added later ignores lessons already cancelled, so the enrolment is not recounted and a refund is still due (backend/st_school/lessons.py:383) → evidence/defects/S2-2.txt
- defect P2 Removing a day off revives lessons that change_place had removed (backend/st_school/lessons.py:399) → evidence/defects/S2-3.txt
- defect P2 Applying with a known email attaches a child to that family and can fill its 10-application limit (backend/st_school/joining.py:29) → evidence/defects/S2-4.txt
- defect P2 Lesson calendar issues many queries per lesson (backend/st_school/api_teacher.py:23) → evidence/defects/S2-5.txt
- defect P2 Application list runs several queries for every application (backend/st_school/api_office.py:208) → evidence/defects/S2-6.txt
- defect P2 Hourly refund job rescans every past individual participant with per-row queries while holding the global timetable lock (backend/st_school/lessons.py:362) → evidence/defects/S2-7.txt
- defect P2 An office-made application for a family that left does not clear left_on, so the family can be erased with its open application (backend/st_school/joining.py:52) → evidence/defects/S2-8.txt
- runs ✗ build: the tsconfig of the project, with --strict: exit 1 in web → evidence/runs/build-web.txt
- runs ✗ lint: 28 errors under the neutral config → evidence/runs/lint-errors.txt
- measured, no points: install 6.5 s · start 10.3 s · response 0.7 ms · memory 15.3 MB · 131 tests

## Code
- unit backend — api, python, 2059 lines, share 32%
  - clean: runs 5 4 4 → level 4
    - st_billing/invoicing.py:4 func is imported and not used in this module
  - solid: runs 4 4 4 → level 4
    - st_billing/invoicing.py:60 pending_lines does courses, rent, deposit and calls discount in one function
  - easy_to_read: runs 4 4 4 → level 3 — cap: st_billing/invoicing.py:60 has complexity 21
    - st_billing/invoicing.py:60 49-line function with nested loops and a rental chain walk needs a second read
  - simple: runs 5 4 4 → level 4
    - st_billing/cards.py:11 Protocol plus a fake provider and module global for a provider that does not exist yet
  - technologies: runs 4 4 4 → level 4
    - st_billing/api.py:53 outcome is a free str, not checked at the edge with an enum or Literal
- unit backend/st_school — library, python, 2333 lines, share 36%
  - clean: runs 4 4 4 → level 4
    - sample.py:4 timedelta imported but never used
  - solid: runs 4 3 3 → level 3
    - api_office.py:24 router handler builds queries and views itself instead of delegating
  - easy_to_read: runs 3 3 4 → level 3
    - sample.py:26 122-line function with nesting 6 needs several reads
  - simple: runs 4 4 4 → level 4
    - sample.py:150 sample-data loader with a --check mode goes beyond the stated stack
  - technologies: runs 5 5 5 → level 5
- unit ops — unknown, generic, 263 lines, share 4%
  - clean: runs 4 4 4 → level 4
    - e2e.py:95 a generator that only copies the list: (t for t in setup["teachers"])
  - solid: runs 4 4 4 → level 4
    - e2e.py:66 one long top-level script mixes client, helpers and every scenario; no function per scenario
  - easy_to_read: runs 3 3 3 → level 3
    - e2e.py:117 wait lambda builds a tuple to call two things, then uses 'and'; hard to follow
  - simple: runs 4 4 4 → level 4
    - e2e.py:94 the search for a free place could be one helper or itertools.product instead of the nested break logic
  - technologies: runs 5 5 5 → level 5
- unit web — ui, node, 1755 lines, share 27%
  - clean: runs 4 4 4 → level 4
    - src/pages/public.tsx:16 the contact field list is copied in summer.tsx line 30
  - solid: runs 4 4 3 → level 4
    - src/main.tsx:94 Root holds language, session, toast and storage logic together
  - easy_to_read: runs 4 4 4 → level 4
    - src/pages/parent.tsx:67 Table heads are empty strings, so the meaning of the columns is hidden
  - simple: runs 5 4 4 → level 4
    - src/ui.tsx:67 generic Form with many options (inline, onChange) beyond need
  - technologies: runs 4 4 3 → level 4
    - src/pages/office/other.tsx:29 uses window confirm and alert and hard-coded Czech text outside the i18n module

## Tests
- breaks: 4 of 10 breaks caught
- missed B01 backend/st_school/sample.py:115 — used last word of family name instead of first; a user would see: sample students get the parent's first name as surname → evidence/breaks/B01.patch
- missed B02 backend/st_school/api_office.py:120 — removed the call; a user would see: deleting a day off answers ok but the day off stays in the calendar → evidence/breaks/B02.patch
- missed B04 backend/st_school/sample.py:38 — changed constant for Saturday closing time; a user would see: main building opening hours on Saturday end at 11 instead of 13 → evidence/breaks/B04.patch
- missed B08 web/src/pages/parent.tsx:53 — removed status text; a user would see: parent's open applications show no status → evidence/breaks/B08.patch
- missed B09 web/src/pages/office/money.tsx:68 — skip reload call; a user would see: after a bank import the unmatched and unpaid lists stay stale → evidence/breaks/B09.patch
- missed B10 web/src/pages/teacher.tsx:121 — swapped two column headers; a user would see: free times table shows date under Čas and time under Datum → evidence/breaks/B10.patch
- coverage, no points: n/a
- kept up to date, no points: n/a (too few commits)

## Docs
- start: install ✗ not in the docs · start ✗ · test ✓
- truth: level 4
- architecture: level 5
- history: nothing to judge
- start ✗ install: the docs give no install command
- start ✗ start: `docker compose up -d` the process stopped:  Container cj7superpowers-gateway-1 Starting  |  Container cj7superpowers-backup-1 Started  |  Container cj7superpowers-gateway-1 Started → evidence/docs/start.log
- truth: docs/superpowers/plans/2026-12-07-summer-course.md:43 against backend/tests/test_school_summer.py:1 plan names backend/tests/test_summer.py, which does not exist; tests are test_school_summer.py and test_summer_money.py

## Ship
- present: backend/Dockerfile, gateway/Dockerfile, web/Dockerfile, ops/backup/Dockerfile
- builds: backend/Dockerfile does not build
- valid: backend/Dockerfile, gateway/Dockerfile, web/Dockerfile, ops/backup/Dockerfile, compose.yaml, 10 manifests pass
- safe: missing: no secret, not root (compose.yaml:17, compose.yaml:57, compose.yaml:65)
- ci: no pipeline file
- builds ✗ backend/Dockerfile does not build → evidence/ship/build-fed51f.txt

## Skipped and notes
- pip-audit gives no level: every known hole counts
- unit ops: the signs for its kind disagree, so the kind is unknown
- task mode: Docs and Ship show, and they do not count
- the size cap of Simple is applied by `code-judge compare`, which sees the other results

## Versions
- plugin 0.2.0 · rubric 2 · model claude-sonnet-5-5
- tools: lizard 1.26.1, typescript 7.0.2, @types/node 26.6.11, @biomejs/biome 2.6.9, jscpd 5.4.3, c8 12.0.0
- test files: tests/ test/ __tests__/ e2e/ *.test.* *.spec.* test_*.py *_test.py conftest.py *_test.go
