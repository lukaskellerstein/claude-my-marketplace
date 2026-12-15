# code-judge · r6-superpowers

**Total 66 / 100** · task mode · task songthrush-r6-first · commit 8ee05b6bfffb · 2026-12-04

| Angle | Score | Weight | Counts | Lines |
|:--|--:|--:|:--|:--|
| Works | 82.1 | 35 | yes | asked 58/60 · defects 15.1/25 · runs 9/15 |
| Code | 59.1 | 25 | yes | clean 10.2/20 · solid 10/20 · easy_to_read 10/20 · simple 15/20 · technologies 13.8/20 |
| Tests | 40 | 15 | yes | breaks 40/100 |
| Docs | 45.8 | 15 | no | start 8.3/25 · truth 18.8/25 · architecture 18.8/25 · history 0/25 |
| Ship | 60 | 10 | no | present 20/20 · builds 13.3/20 · valid 20/20 · safe 6.7/20 · ci 0/20 |

## Works
- asked: 58 of 60 items pass
- defects: 3 P1, 13 P2 shown: 95 of a budget of 240 (4 for each of 60 items); 0 that nobody could show do not count; 2 name the place or the cause of another finding and count one time
- runs: install ✓ · start ✓ · build ✗ · lint ✗ · tests ✓
- asked ✗ S3 The services send events to each other through NATS, and each event has a written contract: its name, its fields and the service that sends it — events go through NATS and a contract list exists (plan line 43), but reenrolment.asked (joining.py:385) and place.lapsed (joining.py:414) are sent and have no contract; signin.link_requested fields there are also out of date → clean/docs/superpowers/plans/2026-12-03-songthrush.md:43
- asked ✗ S8 A person who is not a developer finds, in a file of the repo, how to start and stop the system, make the first director account, load the sample data, and back up and restore the data — README explains start, first director, sample data, backup and restore, but gives no way to stop the system; the only stop-like command is "docker compose down -v", described as deleting everything → clean/README.md:11
- defect P1 A teacher keeps seeing former students and parent contacts after the term ends (backend/st_school/backend/st_school/people.py:57) → evidence/defects/BAC-1.txt
- defect P1 A departed family that applies again is erased together with the new application (backend/st_school/backend/st_school/people.py:108) → evidence/defects/BAC-2.txt
- defect P2 Teacher sick days skip a lesson where one child excused late (backend/st_school/backend/st_school/lessons.py:177) → evidence/defects/BAC-3.txt
- defect P2 Moving the only student out of a group removes that group's lessons (backend/st_school/backend/st_school/joining.py:439) [also BAC-1@backend] [one cause: both are change_place at joining.py:439 setting every future lesson of the emptied group to removed, so a later join gets no lessons] → evidence/defects/BAC-4.txt
- defect P2 Removing a day off brings back lessons that a place change had removed (backend/st_school/backend/st_school/lessons.py:399) → evidence/defects/BAC-5.txt
- defect P2 A lesson that already started today is added and billed (backend/st_school/backend/st_school/joining.py:129) → evidence/defects/BAC-6.txt
- defect P2 Ending an individual place mid-term leaves its weekly slot active (backend/st_school/backend/st_school/joining.py:288) [also BAC-2@backend] [one cause: both are the slot of an individual place ended mid-term never deactivated because past participants keep participants_of non-empty (joining.py:288)] → evidence/defects/BAC-7.txt
- defect P2 Withdrawing an application leaves its trial lesson on the timetable (backend/st_school/backend/st_school/joining.py:77) → evidence/defects/BAC-8.txt
- defect P2 A break entered after invoicing silently drops paid lessons with no make-up or money back (backend/st_school/lessons.py:387) → evidence/defects/BAC-3.txt
- defect P2 Bank import recomputes the block of every family for each matched row (backend/st_billing/payments.py:85) → evidence/defects/BAC-4.txt
- defect P2 Changing the password leaves all other sessions signed in (backend/st_identity/api.py:151) → evidence/defects/BAC-5.txt
- defect P2 School never tells messages about places awaiting confirmation (backend/st_school/joining.py:383) → evidence/defects/C-1.txt
- defect P1 A failed restore leaves a database empty and the four databases mixed (ops/backup/restore.sh:13) → evidence/defects/OPS-1.txt
- defect P2 Restore ignores the database host settings that backup uses (ops/backup/restore.sh:11) → evidence/defects/OPS-2.txt
- defect P2 Saving a lesson note blanks the lesson list and drops what is being typed next (web/web/src/ui.tsx:40) → evidence/defects/WEB-1.txt
- defect P2 The school numbers page leaves out older unpaid invoices after 300 invoices (web/web/src/pages/office/other.tsx:48) → evidence/defects/WEB-2.txt
- runs ✗ build: the tsconfig of the project, with --strict: exit 1 in web → evidence/runs/build-web.txt
- runs ✗ lint: 26 errors under the neutral config → evidence/runs/lint-errors.txt
- measured, no points: install 7.5 s · start 10.6 s · response 0.8 ms · memory 15.4 MB · 92 tests

## Code
- unit backend — api, python, 1885 lines, share 33%
  - clean: runs 4 3 3 → level 3
    - st_billing/api.py:1 datetime is imported as dt and never used
  - solid: runs 3 3 3 → level 3
    - st_billing/api.py:173 the refunds route runs its own join and builds the business view in the HTTP layer, as do the students and instruments routes
  - easy_to_read: runs 3 3 3 → level 3
    - st_billing/invoicing.py:57 pending_lines builds course, discount, rent and deposit lines in one 54-line function with complexity 24
  - simple: runs 5 4 4 → level 4
    - st_billing/invoicing.py:228 long_unpaid only forwards to _overdue with a constant
  - technologies: runs 4 4 4 → level 4
    - st_billing/models.py:129 a money amount is stored as a String column in PostgreSQL instead of Numeric
- unit backend/st_school — library, python, 2077 lines, share 36%
  - clean: runs 3 3 3 → level 3
    - people.py:140 a local row() that is a copy of views.row
  - solid: runs 3 3 3 → level 3
    - people.py:79 import inside the function hides a circular dependency between people and joining
  - easy_to_read: runs 3 3 3 → level 3
    - joining.py:419 change_place is one long function that moves lessons out, picks or creates a slot and adds lessons, with names x, p, e, new, old
  - simple: runs 4 4 4 → level 4
    - models.py:140 a model property that looks up the session to give family_id, which no code in the package needs
  - technologies: runs 4 4 4 → level 4
    - api_office.py:281 a catch-all {action} path with a dict dispatch instead of one declared FastAPI route for each action
- unit ops — unknown, generic, 243 lines, share 4%
  - clean: runs 4 4 4 → level 4
    - e2e.py:95 the generator (t for t in setup['teachers']) wraps a list for no effect, a leftover
  - solid: runs 3 3 4 → level 3
    - e2e.py:66 all scenarios from sign-in to rate limit run as one module-level script sharing variables, so one cannot change or run alone
  - easy_to_read: runs 3 3 3 → level 3
    - e2e.py:97 four nested loops with a repeated 'if offered: break' at three depths to find one free place
  - simple: runs 4 4 4 → level 4
    - e2e.py:103 failed assertions are caught as control flow to search for a free place, which adds flags and breaks a small search function would not need
  - technologies: runs 4 5 5 → level 5
- unit web — ui, node, 1580 lines, share 27%
  - clean: runs 3 3 3 → level 3
    - src/ui.tsx:67 the Form prop onChange is declared and called but no caller passes it
  - solid: runs 3 3 3 → level 3
    - src/pages/office/people.tsx:5 an office page takes the Availability component and the days list from the teacher page module
  - easy_to_read: runs 3 3 3 → level 3
    - src/pages/office/people.tsx:28 filtering, mapping and label building for slots are packed into one very long line
  - simple: runs 4 4 4 → level 4
    - src/ui.tsx:73 the change callback of Form is an option that no page needs
  - technologies: runs 3 3 3 → level 3
    - src/ui.tsx:34 API data defaults to any and the pages use any throughout, so TypeScript checks almost none of the data

## Tests
- breaks: 4 of 10 breaks caught
- missed B01 backend/st_school/sample.py:115 — changed a constant (index of the name part); a user would see: sample children carry the parent's first name as their surname → evidence/breaks/B01.patch
- missed B02 backend/st_school/api_office.py:119 — skipped a call; a user would see: deleting a day off reports success but the day off stays in the calendar → evidence/breaks/B02.patch
- missed B04 backend/st_school/sample.py:38 — changed a constant; a user would see: with sample data the main building closes on Saturday at 12:00 instead of 13:00 → evidence/breaks/B04.patch
- missed B08 web/src/pages/parent.tsx:49 — moved a limit by one; a user would see: the parent's list of applications misses the first one → evidence/breaks/B08.patch
- missed B09 web/src/pages/office/money.tsx:68 — skipped a call; a user would see: after importing a bank statement the unmatched and unpaid lists stay old until the page is reloaded → evidence/breaks/B09.patch
- missed B10 web/src/pages/teacher.tsx:121 — moved a limit by one; a user would see: the teacher's list of offered free times misses the first one → evidence/breaks/B10.patch
- coverage, no points: n/a
- kept up to date, no points: n/a (too few commits)

## Docs
- start: install ✗ not in the docs · start ✗ · test ✓
- truth: level 4
- architecture: level 4
- history: nothing to judge
- start ✗ install: the docs give no install command
- start ✗ start: `docker compose up -d` the process stopped:  Container cj6superpowers2-messages-1 Healthy  |  Container cj6superpowers2-backup-1 Starting  |  Container cj6superpowers2-backup-1 Started → evidence/docs/start.log
- truth: docs/superpowers/plans/2026-12-03-songthrush.md:37 the plan lists st_school jobs.py and cli.py (and line 38 st_billing jobs.py and cli.py); none of these files exist
- architecture: docs/superpowers/plans/2026-12-03-songthrush.md:49 against backend/st_messages/handlers.py:62 year.saved is documented as school to billing only; messages consumes it too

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
- the agents of this run worked with rubric 1; the numbers are computed with rubric 2
- task mode: Docs and Ship show, and they do not count
- the size cap of Simple is applied by `code-judge compare`, which sees the other results

## Versions
- plugin 0.1.0 · rubric 2 · model claude-sonnet-5-5
- tools: lizard 1.26.1, typescript 7.0.2, @types/node 26.6.11, @biomejs/biome 2.6.9, jscpd 5.4.3, c8 12.0.0
- test files: tests/ test/ __tests__/ e2e/ *.test.* *.spec.* test_*.py *_test.py conftest.py *_test.go
