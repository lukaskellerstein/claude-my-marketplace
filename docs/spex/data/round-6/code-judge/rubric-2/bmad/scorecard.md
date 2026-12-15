# code-judge · r6-bmad

**Total 64.1 / 100** · task mode · task songthrush-r6-first · commit 85f5b7193bb9 · 2026-12-04

| Angle | Score | Weight | Counts | Lines |
|:--|--:|--:|:--|:--|
| Works | 85.8 | 35 | yes | asked 59/60 · defects 20.8/25 · runs 6/15 |
| Code | 72.3 | 25 | yes | clean 15/20 · solid 12.3/20 · easy_to_read 10.4/20 · simple 17.1/20 · technologies 17.4/20 |
| Tests | 0 | 15 | yes | breaks 0/100 |
| Docs | 37.5 | 15 | no | start 0/25 · truth 12.5/25 · architecture 25/25 · history 0/25 |
| Ship | 66.7 | 10 | no | present 20/20 · builds 20/20 · valid 20/20 · safe 6.7/20 · ci 0/20 |

## Works
- asked: 59 of 60 items pass
- defects: 0 P1, 8 P2 shown: 40 of a budget of 240 (4 for each of 60 items); 2 that nobody could show do not count; 1 name the place or the cause of another finding and count one time
- runs: install ✓ · start ✓ · build ✗ · lint ✗ · tests ✗
- asked ✗ X1 A teacher cancels a lesson on the same day: an email and a text message are in the outbox; with no make-up by the end of the term, the money comes back on the family's next invoice, and the lesson does not count for the teacher's pay — a teacher account cannot cancel a lesson before it starts (409 lesson_not_started), and the text message is only sent for a lesson not yet started, so a teacher's own same-day cancellation gives no SMS. When the office entered it as cancelled by teacher: email, SMS, money back and no pay were all se … → evidence/asked/t1-X1.txt
- defect P2 Copied-back backup folder stops all backups and restores (ops/ops/backup/entrypoint.sh:8) → evidence/defects/OPS-1.txt
- defect P2 Accepted addresses with a stray dot can never be emailed (services/messages/app/email.py:48) [also SER-1@services-messages] [one cause: both are the same To-header build with Address(addr_spec=...) in email.py that raises on addresses the school check accepts, so the message is retried for ever] → evidence/defects/ROO-1.txt
- defect P2 The re-enrolment round screen grows with the square of the pending places (services/school/app/reenrolment_api.py:85) → evidence/defects/SER-1.txt
- defect P2 A calendar change reloads every class group for each enrolment (services/school/app/lessons.py:628) → evidence/defects/SER-2.txt
- defect P2 A new break leaves booked make-up lessons scheduled inside it (services/school/app/api.py:326) → evidence/defects/SER-3.txt
- defect P2 Concerts page builds a full student list for every program entry of every upcoming concert (web/src/areas/concerts/ConcertsPage.tsx:233) → evidence/defects/WEB-1.txt
- defect P2 Bank page renders every unpaid invoice inside every unmatched bank row (web/src/areas/billing/BankPage.tsx:123) → evidence/defects/WEB-2.txt
- defect P2 Older messages button stops working after many new messages arrive (web/src/areas/messages/SentLogPage.tsx:32) → evidence/defects/WEB-3.txt
- runs ✗ build: the tsconfig of the project, with --strict: exit 1 in web → evidence/runs/build-web.txt
- runs ✗ lint: 11 errors under the neutral config → evidence/runs/lint-errors.txt
- runs ✗ tests: `scripts/test.sh` exits 1: FAILED: common identity school billing messages gateway backup → evidence/runs/tests-1.txt
- measured, no points: install 8.4 s · start 10.9 s · response 0.9 ms · memory 15.5 MB · 185 tests

## Code
- unit . — unknown, generic, 296 lines, share 1%
  - clean: runs 4 4 4 → level 4
    - scripts/test.sh:14 the suite names are typed again here, in the usage text and in the header comment although the array `all` already holds them
  - solid: runs 4 4 4 → level 4
    - scripts/restore.sh:58 one script holds argument parsing, a hand-made process lock, failure reporting, the restore steps and the operator guidance
  - easy_to_read: runs 4 4 4 → level 4
    - scripts/restore.sh:134 the outcome depends on the global stage, saved, rerun, earlier and the marker file across several traps and functions, which takes a second read
  - simple: runs 4 4 4 → level 4
    - scripts/restore.sh:67 a second takeover lock with repeated liveness checks is elaborate machinery for a restore that an operator runs by hand
  - technologies: runs 5 5 5 → level 5
- unit libs/common — api, python, 1101 lines, share 4%
  - clean: runs 4 4 4 → level 4
    - songthrush_common/events.py:109 clear_stream repeats the connect options and connect-then-close wrapper already written in delete_stream at line 92
  - solid: runs 4 4 4 → level 4
    - songthrush_common/outbox.py:76 the generic outbox also carries family export and erasure rules and knows the payload fields family_id and families, although the package says no domain rules live here
  - easy_to_read: runs 4 4 4 → level 4
    - songthrush_common/erasure.py:37 erased reads like a pure check but also takes an advisory lock held until the transaction ends
  - simple: runs 5 4 5 → level 4 — cap: no file uses nats-py
    - songthrush_common/auth.py:109 an access tuple of kind and sorted roles is stored, but this package only checks that the mark exists
  - technologies: runs 5 4 4 → level 4
    - songthrush_common/worker.py:44 the async NATS client runs in its own thread with a second event loop instead of as tasks in the FastAPI lifespan
- unit ops — unknown, generic, 1202 lines, share 5%
  - clean: runs 4 4 4 → level 4
    - seed/school.py:171 the poll loop with a 120 second deadline is written again in seed/identity.py and seed/billing.py
  - solid: runs 3 3 3 → level 3
    - backup/backup.py:1 one module of almost 800 lines holds postgres calls, file handling, the erasure ledger, scheduling, health, restore and the command line
  - easy_to_read: runs 4 4 4 → level 3 — cap: backup/backup.py:734 has complexity 21
    - seed/school.py:334 a fake ApiError teacher_busy is raised only to make the planner skip a slot the script does not want
  - simple: runs 5 5 4 → level 5
  - technologies: runs 4 4 5 → level 4
    - seed/school.py:184 FastAPI route functions are called directly as a library, with sessions and principals passed by hand around dependency injection
- unit services/billing — library, python, 3324 lines, share 13%
  - clean: runs 4 4 4 → level 4
    - app/instruments_api.py:53 DepositBody repeats RepaidBody of app/api.py: the same optional note with the same limits, written twice
  - solid: runs 3 3 4 → level 3
    - app/invoicing.py:335 one module holds term listing, charge planning, issuing, event publishing, invoice reading and money back
  - easy_to_read: runs 4 4 4 → level 3 — cap: migrations/versions/0002_money.py:34 is 226 lines long; app/invoicing.py:335 has complexity 21
    - app/invoicing.py:284 _plan_family takes eight parameters, several of them lists of the same types that only the docstring tells apart
  - simple: runs 4 4 4 → level 4
    - app/card.py:28 a provider protocol for the single fake provider adds a layer nothing depends on
  - technologies: runs 5 4 4 → level 4
    - app/card_page.py:42 a page with markup, style and script is hand-built as a Python format string, outside FastAPI templating and the React UI
- unit services/identity — library, python, 809 lines, share 3%
  - clean: runs 4 4 4 → level 4
    - app/api.py:248 the password rate-limit dictionary and its two keys are copied from sign_in_with_password at line 115
  - solid: runs 4 3 4 → level 4
    - app/api.py:158 the route handler itself queries parents, creates sign-in links and publishes the event, mixing HTTP with the domain operation
  - easy_to_read: runs 4 4 4 → level 4
    - app/api.py:112 token, account, found, usable and limited are juggled across a nested transaction block, so the sign-in flow needs a second read
  - simple: runs 5 5 5 → level 4 — cap: no file uses argon2-cffi
  - technologies: runs 5 5 4 → level 5
- unit services/messages — library, python, 1759 lines, share 7%
  - clean: runs 4 4 4 → level 4
    - app/sms.py:39 the stamped name, temporary file, fsync and atomic replace are copied from app/email.py instead of shared
  - solid: runs 3 3 3 → level 3
    - app/rules.py:14 one module holds message choices, expiry, bulk targeting, number and date formats and every email and SMS text
  - easy_to_read: runs 3 4 4 → level 3 — cap: app/handlers.py:158 is 248 lines long; app/handlers.py:158 has cognitive complexity 43
    - app/handlers.py:158 a 248-line function of nested closures; following one event means scanning from the definition to the list at the end
  - simple: runs 4 4 4 → level 4
    - app/config.py:6 settings and factories choose a sender although only the file implementation exists for email and SMS
  - technologies: runs 5 5 5 → level 5
- unit services/school — library, python, 7863 lines, share 30%
  - clean: runs 4 4 4 → level 4
    - app/placement.py:143 the untouched-entry test (no mark and no note) is written again although lessons.py has _untouched for it
  - solid: runs 3 3 3 → level 3
    - app/api.py:221 the base router module calls up into lessons, which builds on its helpers, so the cycle is hidden by a local import
  - easy_to_read: runs 3 3 3 → level 3
    - app/timetable.py:317 _bookings is 198 lines with nested closures and many ignore flags, and needs more than one read
  - simple: runs 4 4 4 → level 4
    - app/timetable.py:603 many boolean and ignore options, including a tri-state concerts flag, pile every caller's case into one function
  - technologies: runs 5 4 4 → level 4
    - app/api.py:254 endpoints return hand-built dicts with no response models, unlike the way FastAPI documents typed responses
- unit web — ui, node, 9819 lines, share 38%
  - clean: runs 4 4 4 → level 4
    - src/areas/buildings/BuildingsPage.tsx:232 a checkbox label written by hand although the shared Check component does exactly this
  - solid: runs 4 3 4 → level 4
    - src/areas/concerts/ConcertsPage.tsx:10 the general TextField lives in the joining feature folder, so unrelated areas depend on joining
  - easy_to_read: runs 4 4 4 → level 3 — cap: src/areas/concerts/ConcertsPage.tsx:30 is 176 lines long; src/areas/lessons/LessonCard.tsx:40 has complexity 29
    - src/areas/joining/ApplicationCard.tsx:275 the boolean named group means the application is for a group course, while a few lines above group means a group slot
  - simple: runs 5 5 5 → level 5
  - technologies: runs 4 5 5 → level 5

## Tests
- breaks: 0 of 9 breaks caught
- missed B02 services/school/app/lessons.py:872 — skipped a call; a user would see: an ended enrolment of a family that has not left keeps its lessons after the end date → evidence/breaks/B02.patch
- missed B03 services/school/migrations/versions/0004_lessons.py:109 — removed a guard; a user would see: a cancelled lesson still blocks its teacher and room, so booking another lesson in that time fails → evidence/breaks/B03.patch
- missed B06 ops/seed/school.py:450 — turned a condition around; a user would see: running the seed script does nothing, so there is no demo data → evidence/breaks/B06.patch
- missed B07 services/school/app/lessons_api.py:336 — returned early; a user would see: the office excusing a student for a parent has no effect → evidence/breaks/B07.patch
- missed B09 services/messages/app/handlers.py:51 — changed a constant; a user would see: a family's phone number is missing in the messages area → evidence/breaks/B09.patch
- missed B10 services/billing/app/pay.py:162 — changed a constant; a user would see: closing an already closed month again returns no figures → evidence/breaks/B10.patch
- missed S01 libs/common/songthrush_common/auth.py:115 — turned a condition around; a user would see: calls between services are refused, so features that need another service fail → evidence/breaks/S01.patch
- missed S02 services/school/app/placement.py:311 — returned early; a user would see: changing the weekly time moves an enrolment's end date even when the day has no teaching → evidence/breaks/S02.patch
- missed S03 services/school/app/placement.py:73 — moved the limit by one; a user would see: a change starting today is refused as an invalid date → evidence/breaks/S03.patch
- coverage, no points: n/a
- kept up to date, no points: n/a (too few commits)

## Docs
- start: install ✗ not in the docs · start ✗ · test ✗
- truth: level 3 (capped from 5: 4 of 19 references lead nowhere (README.md:26 .env, README.md:207 .env, README.md:207 .env))
- architecture: level 5
- history: nothing to judge
- start ✗ install: the docs give no install command
- start ✗ start: `docker compose up -d --build --wait` the process stopped:  Container cj6bmad-identity-db-1 Healthy  |  Container cj6bmad-school-1 Healthy  |  Container cj6bmad-backup-1 Healthy → evidence/docs/start.log
- start ✗ test: `scripts/test.sh` fails → evidence/docs/test.txt

## Ship
- present: gateway/Dockerfile, web/Dockerfile, gateway/tests/Dockerfile, libs/common/Dockerfile
- builds: gateway/Dockerfile, web/Dockerfile, gateway/tests/Dockerfile builds; no EXPOSE, so no answer to check
- valid: gateway/Dockerfile, web/Dockerfile, gateway/tests/Dockerfile, libs/common/Dockerfile, ops/backup/Dockerfile, ops/e2e/Dockerfile, ops/nats/Dockerfile, services/billing/Dockerfile, services/identity/Dockerfile, services/messages/Dockerfile, services/school/Dockerfile, compose.test.yaml, compose.yaml, 10 manifests pass
- safe: missing: no secret, not root (compose.yaml:18, compose.yaml:70, compose.yaml:80)
- ci: no pipeline file

## Skipped and notes
- unit .: the signs for its kind disagree, so the kind is unknown
- unit ops: the signs for its kind disagree, so the kind is unknown
- 143 lines named a tool or an id of a tool; the blind copy hides the name
- only 9 of 10 breaks could be made
- .: scripts/test.sh (595 red): red on the code as it is, so a break is caught there only when more tests fail
- the agents of this run worked with rubric 1; the numbers are computed with rubric 2
- task mode: Docs and Ship show, and they do not count
- the size cap of Simple is applied by `code-judge compare`, which sees the other results

## Versions
- plugin 0.1.0 · rubric 2 · model claude-sonnet-5-5
- tools: lizard 1.26.1, typescript 7.0.2, @types/node 26.6.11, @biomejs/biome 2.6.9, jscpd 5.4.3, c8 12.0.0
- test files: tests/ test/ __tests__/ e2e/ *.test.* *.spec.* test_*.py *_test.py conftest.py *_test.go
