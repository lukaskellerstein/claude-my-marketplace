# code-judge · r6-spex

**Total 73.6 / 100** · task mode · task songthrush-r6-first · commit e3c6a9292476 · 2026-12-04

| Angle | Score | Weight | Counts | Lines |
|:--|--:|--:|:--|:--|
| Works | 86.6 | 35 | yes | asked 59/60 · defects 15.6/25 · runs 12/15 |
| Code | 63.6 | 25 | yes | clean 13.4/20 · solid 10.1/20 · easy_to_read 10.1/20 · simple 15.1/20 · technologies 15.1/20 |
| Tests | 60 | 15 | yes | breaks 60/100 |
| Docs | 52.1 | 15 | no | start 8.3/25 · truth 12.5/25 · architecture 12.5/25 · history 18.8/25 |
| Ship | 66.7 | 10 | no | present 20/20 · builds 20/20 · valid 20/20 · safe 6.7/20 · ci 0/20 |

## Works
- asked: 59 of 60 items pass
- defects: 3 P1, 12 P2 shown: 90 of a budget of 240 (4 for each of 60 items); 2 that nobody could show do not count; 1 name the place or the cause of another finding and count one time
- runs: install ✓ · start ✓ · build ✗ · lint ✓ · tests ✓
- asked ✗ S3 The services send events to each other through NATS, and each event has a written contract: its name, its fields and the service that sends it — events go through NATS, but no written contract per event: billing_facts fields exist only in code (billing_feed.py:203), sessions_revoked has no field list, message.requested names no sender → evidence/asked/t1-S3.txt
- defect P1 Applicant who declines an offer is deleted within the hour (backend/songthrush/school/retention.py:52) [also ROO-1] → evidence/defects/BAC-1.txt
- defect P2 Deposit offered for pay-back before it was ever charged (backend/songthrush/billing/deposits.py:46) → evidence/defects/BAC-2.txt
- defect P2 Money back by bank is due even when the invoice was never paid (backend/songthrush/billing/invoicing.py:198) → evidence/defects/BAC-3.txt
- defect P2 A lesson added mid-term gets past lessons, also in closed months (backend/songthrush/school/timetable.py:188) → evidence/defects/BAC-4.txt
- defect P1 One failing database leaves no pre-restore copy of any (backup/backup/restore.sh:38) → evidence/defects/BAC-1.txt
- defect P2 A named backup starting with a digit is deleted at once (backup/backup/backup.sh:36) → evidence/defects/BAC-2.txt
- defect P2 A copy made before 02:00 cancels that night's backup (backup/backup/schedule.sh:15) → evidence/defects/BAC-3.txt
- defect P2 The web ignores 401 not_signed_in after the first load (web/src/api.ts:28) → evidence/defects/CON-1.txt
- defect P1 Money back for term 1 misses the term 2 invoice (backend/songthrush/school/makeups.py:121) → evidence/defects/ROO-2.txt
- defect P2 Cancelling a teacher's day overwrites lessons already marked attended (backend/songthrush/school/attendance.py:265) → evidence/defects/ROO-3.txt
- defect P2 A timetable change rewrites or deletes today's already held lesson (backend/songthrush/school/planning.py:731) → evidence/defects/ROO-4.txt
- defect P2 A student who joins a group is added unmarked to cancelled lessons (backend/songthrush/school/planning.py:741) → evidence/defects/ROO-5.txt
- defect P2 The language from a sign-in link is lost on the next page load (web/src/i18n/index.ts:32) → evidence/defects/WEB-1.txt
- defect P2 Deposit list stays stale after payments are loaded or assigned (web/src/pages/Payments.tsx:67) → evidence/defects/WEB-2.txt
- defect P2 An old instrument error or notice hides the result of renting (web/src/pages/Rentals.tsx:58) → evidence/defects/WEB-3.txt
- runs ✗ build: the tsconfig of the project, with --strict: exit 1 in web → evidence/runs/build-web.txt
- measured, no points: install 3.5 s · start 16 s · response 1.1 ms · memory 15.3 MB · 127 tests

## Code
- unit . — unknown, generic, 66 lines, share 1%
  - clean: runs 4 5 5 → level 5
  - solid: runs 4 4 4 → level 4
    - scripts/restore.sh:10 the script keeps its own hand-written list of the compose services to stop, so a change in compose.yaml has to be repeated here
  - easy_to_read: runs 4 4 4 → level 4
    - scripts/restore.sh:18 the variable night holds any backup name, including the before-restore copies, so the name says less than it should
  - simple: runs 5 5 5 → level 5
  - technologies: runs 5 5 5 → level 5
- unit backend — unknown, python, 8548 lines, share 65%
  - clean: runs 4 4 4 → level 4
    - songthrush/billing/invoicing.py:49 today() and the PRAGUE zone are a second copy of the ones in school/planning.py
  - solid: runs 3 3 3 → level 3
    - songthrush/school/planning.py:1 one 790-line module holds time helpers, confirmation rounds, clash rules, concert occupancy, freed places and the generation of dated lessons
  - easy_to_read: runs 4 4 3 → level 3 — cap: songthrush/school/planning.py:324 is 104 lines long; songthrush/school/planning.py:324 has complexity 40; songthrush/school/planning.py:324 has cognitive complexity 34
    - songthrush/school/planning.py:324 _check is over 100 lines that validate input, count group places and gather six kinds of busy times in one body
  - simple: runs 4 5 5 → level 4 — cap: no file uses nats-py
    - songthrush/school/billing_feed.py:230 refresh() only calls tell(db), a layer that adds nothing
  - technologies: runs 4 4 4 → level 4
    - songthrush/school/models.py:127 times of day are stored as 5-character strings, not a PostgreSQL time type, and parsed by hand for arithmetic
- unit backup — unknown, generic, 109 lines, share 1%
  - clean: runs 4 4 4 → level 4
    - schedule.sh:8 the default of BACKUPS is written again here, a copy of the one in databases.sh
  - solid: runs 4 4 4 → level 4
    - backup.sh:34 backup.sh knows the name that restore.sh gives its safety copy and changes what it does by it
  - easy_to_read: runs 4 4 4 → level 4
    - schedule.sh:13 due() rewrites its own positional parameters with a glob so that line 14 can test whether any copy exists, which needs a second read
  - simple: runs 5 5 5 → level 5
  - technologies: runs 5 5 5 → level 5
- unit web — ui, node, 4375 lines, share 33%
  - clean: runs 3 3 3 → level 3
    - src/pages/Accounts.tsx:35 repeats the run, error and notice handling that useData already provides, and Page's title and alerts at line 64
  - solid: runs 3 3 3 → level 3
    - src/pages/Concerts.tsx:7 pages import shared domain types from other page and form modules (Family from Families, Building from HoursForm, Teacher from Teachers), so pages depend on each other's insides
  - easy_to_read: runs 4 4 4 → level 3 — cap: src/pages/Timetable.tsx:229 is 182 lines long
    - src/pages/Rentals.tsx:40 a function named years formats a single term's school year label
  - simple: runs 5 4 4 → level 4
    - src/pages/Accounts.tsx:18 four pieces of state and a fetch effect could be replaced by the existing useData hook
  - technologies: runs 4 4 4 → level 4
    - src/pages/Timetable.tsx:199 translation keys built from strings are forced with 'as Key', which switches off the TypeScript check, a cast repeated across many pages

## Tests
- breaks: 6 of 10 breaks caught
- missed B03 web/src/pages/Page.tsx:9 — changed a constant; a user would see: every page heading shows as a very small heading → evidence/breaks/B03.patch
- missed B04 web/src/pages/Buildings.tsx:45 — changed a constant; a user would see: the form for a new room is labelled as a new building → evidence/breaks/B04.patch
- missed B05 web/src/pages/Accounts.tsx:116 — skipped a call; a user would see: confirming to close a staff account leaves the account open → evidence/breaks/B05.patch
- missed B07 backend/songthrush/school/makeups.py:248 — changed the sort order; a user would see: the teacher's room choices are sorted by room name instead of by building → evidence/breaks/B07.patch
- coverage, no points: n/a
- kept up to date, no points: n/a (too few commits)

## Docs
- start: install ✗ not in the docs · start ✗ · test ✓
- truth: level 3 (capped from 4: 12 of 28 references lead nowhere (AGENTS.md:6 .beads/dolt/, AGENTS.md:9 .beads/issues.jsonl, AGENTS.md:70 .beads/issues.jsonl))
- architecture: level 3
- history: level 4
- start ✗ install: the docs give no install command
- start ✗ start: `docker compose up --detach --build --wait` the process stopped:  Container cj6spex-school-1 Healthy  |  Container cj6spex-messages-1 Healthy  |  Container cj6spex-backup-1 Healthy → evidence/docs/start.log
- truth: README.md:89 against backend/songthrush/school/retention.py:52 the docs delete a never-joined applicant 365 days after the last application, but only open (waiting or offered) applications are protected by that year, so one whose only application was declined is deleted by the next hourly job and cannot be reopened as README line 163 says
- architecture: README.md:397 against compose.yaml:178 the docs name the folders, one per service with its own database, the web UI and the gateway, but do not list the four services with their jobs and never say that they talk through NATS events (or over HTTP for the data download)
- history: specs/015-personal-data.md:34 against backend/songthrush/school/retention.py:52 D9 and A5 say an applicant who never joined is deleted 365 days after the last application, but one with only a declined application is deleted at the next hourly run

## Ship
- present: backend/Dockerfile, backup/Dockerfile, web/Dockerfile, compose.yaml
- builds: backend/Dockerfile, backup/Dockerfile, web/Dockerfile builds; no EXPOSE, so no answer to check
- valid: backend/Dockerfile, backup/Dockerfile, web/Dockerfile, compose.yaml, 8 manifests pass
- safe: missing: no secret, not root (compose.yaml:156, compose.yaml:162, compose.yaml:168)
- ci: no pipeline file

## Skipped and notes
- pip-audit gives no level: every known hole counts
- unit .: the signs for its kind disagree, so the kind is unknown
- unit backend: the signs for its kind disagree, so the kind is unknown
- unit backup: the signs for its kind disagree, so the kind is unknown
- 9 lines named a tool or an id of a tool; the blind copy hides the name
- the agents of this run worked with rubric 1; the numbers are computed with rubric 2
- task mode: Docs and Ship show, and they do not count
- the size cap of Simple is applied by `code-judge compare`, which sees the other results

## Versions
- plugin 0.1.0 · rubric 2 · model claude-sonnet-5-5
- tools: lizard 1.26.1, typescript 7.0.2, @types/node 26.6.11, @biomejs/biome 2.6.9, jscpd 5.4.3, c8 12.0.0
- test files: tests/ test/ __tests__/ e2e/ *.test.* *.spec.* test_*.py *_test.py conftest.py *_test.go
