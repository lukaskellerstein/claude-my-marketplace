# code-judge · r7-speckit

**Total 64.4 / 100** · task mode · task songthrush-r7 · commit e861ccc7aa66 · 2026-12-09

| Angle | Score | Weight | Counts | Lines |
|:--|--:|--:|:--|:--|
| Works | 87.7 | 35 | yes | asked 56.4/60 · defects 19.3/25 · runs 12/15 |
| Code | 70.4 | 25 | yes | clean 14.7/20 · solid 12.4/20 · easy_to_read 10.9/20 · simple 13.8/20 · technologies 18.6/20 |
| Tests | 0 | 15 | yes | breaks 0/100 |
| Docs | 64.6 | 15 | no | start 8.3/25 · truth 12.5/25 · architecture 18.8/25 · history 25/25 |
| Ship | 66.7 | 10 | no | present 20/20 · builds 20/20 · valid 20/20 · safe 6.7/20 · ci 0/20 |

## Works
- asked: 62 of 66 items pass
- defects: 1 P1, 10 P2 shown: 60 of a budget of 264 (4 for each of 66 items); 0 that nobody could show do not count
- runs: install ✓ · start ✓ · build ✗ · lint ✓ · tests ✓
- asked ✗ S3 The services send events to each other through NATS, and each event has a written contract: its name, its fields and the service that sends it — contracts/events.md lists event names and senders, but teacher_changed, makeup_booked and payment_reminder_due have no fields written → evidence/asked/t1-S3.txt
- asked ✗ S8 A person who is not a developer finds, in a file of the repo, how to start and stop the system, make the first director account, load the sample data, and back up and restore the data — README explains start, create-director, sample-data, backup and restore, but nothing on how to stop the system → evidence/asked/t1-S8.txt
- asked ✗ R1 The director sees students per instrument and course in a term, the waiting lists, room use in the week, each teacher's hours in a month, the unpaid invoices with the sum, and per course the lessons by their mark — director Overview page is blank: it crashes with e.family.map is not a function because the unpaid report returns family as a string; the API data exist → evidence/asked/t1-R1.png
- asked ✗ L1 Everything that parents see is in Czech and in English; the staff pages are in Czech — parent Continuing page (/confirmation) shows raw keys accounts.name and timetable.when as column headings in both Czech and English → evidence/asked/t2-L1-en.png
- defect P2 Statement upload scans every invoice for every row (services/billing/app/api/statements.py:62) → evidence/defects/S1-1.txt
- defect P2 Failed backups still prune, so all good copies can be deleted (ops/backup/backup.sh:97) → evidence/defects/S1-2.txt
- defect P2 Pay calculation scans every rate for every lesson (services/billing/app/domain/pay.py:42) → evidence/defects/S2-1.txt
- defect P2 Every email or text write scans the whole outbox folder (services/messages/app/adapters/email.py:21) → evidence/defects/S3-1.txt
- defect P2 Changing a group's time deletes the trial visitors and does not put them back (services/school/app/db/timetable.py:579) → evidence/defects/S5-1.txt
- defect P2 Putting a closed month back fails when a make-up booking points at a lesson of that month (services/school/app/domain/journal.py:83) → evidence/defects/S5-2.txt
- defect P2 Cancel-days silently stops after 100 days (web/src/features/office/timetable/Timetable.tsx:35) → evidence/defects/S6-1.txt
- defect P2 Move form keeps the previous lesson's values (web/src/features/office/timetable/Timetable.tsx:107) → evidence/defects/S6-2.txt
- defect P2 Declining the warning still resets the form (web/src/components/Crud.tsx:57) → evidence/defects/S6-3.txt
- defect P2 Summer course edit cannot clear optional fields (web/src/features/office/summer/Summer.tsx:24) → evidence/defects/S6-4.txt
- defect P1 a secret in a file: services/identity/app/main.py:33 generic-api-key
- runs ✗ build: the neutral tsconfig of the plugin: exit 1 in e2e → evidence/runs/build-e2e.txt
- measured, no points: install 27.5 s · start 24.7 s · response 0.7 ms · memory 9.4 MB · 175 tests

## Code
- unit . — unknown, generic, 12 lines, share 0%
  - clean: runs 4 5 5 → level 5
  - solid: runs 5 5 5 → level 5
  - easy_to_read: runs 4 4 4 → level 4
    - deploy/k8s/base/init.sh:10 eval with a built variable name is hard to follow
  - simple: runs 5 5 5 → level 5
  - technologies: runs 5 4 5 → level 5
- unit e2e — unknown, node, 249 lines, share 2%
  - clean: runs 4 4 4 → level 4
    - perf/run.sh:7 the throw-away environment exports are repeated from run.sh and restore/lib.sh
  - solid: runs 4 4 4 → level 4
    - restore/test_restore.sh:1 one script sets up data, drives parents, backs up, changes and checks restore
  - easy_to_read: runs 3 3 3 → level 3
    - restore/test_sample_data.sh:21 eventually_copy name says nothing about waiting for a backup
  - simple: runs 4 4 4 → level 4
    - restore/test_restore.sh:102 fixed sleeps and a long chain of steps make the test heavier than needed
  - technologies: runs 5 4 5 → level 5
- unit libs/common — api, python, 948 lines, share 6%
  - clean: runs 4 4 4 → level 4
    - common/journal.py:14 row() near copy of api.row() with a different column rule
  - solid: runs 4 4 4 → level 4
    - common/events.py:101 Bus does outbox relay, consuming, request and reply, lag and purge in one class
  - easy_to_read: runs 4 4 4 → level 4
    - common/web.py:84 csrf_exempt or the null-byte tuple trick needs a second read
  - simple: runs 4 4 4 → level 4
    - common/api.py:50 resource factory with five hooks builds routes inside a closure
  - technologies: runs 5 5 5 → level 5
- unit ops — unknown, generic, 192 lines, share 1%
  - clean: runs 4 4 3 → level 4
    - postgres/init.sh:1 init.sh is copied in deploy/k8s/base (16 lines)
  - solid: runs 4 4 4 → level 4
    - backup/backup.sh:143 one script does scheduling, dump, prune, list and restore
  - easy_to_read: runs 4 4 4 → level 4
    - backup/backup.sh:73 date comparison through sort and head is hard to follow
  - simple: runs 4 4 4 → level 4
    - backup/backup.sh:47 pending check parses JSON by string match
  - technologies: runs 4 4 5 → level 4
    - backup/backup.sh:35 pause/resume HTTP calls via wget in shell; GNU date and stat flags tie it to one image
- unit services/billing — library, python, 3733 lines, share 24%
  - clean: runs 4 4 4 → level 4
    - app/api/cards.py:68 nine lines copied between cards.py and summer.py
  - solid: runs 3 4 3 → level 3
    - app/domain/journal.py:163 apply restores four kinds of record, publishes events and settles accounts in one function
  - easy_to_read: runs 3 4 4 → level 3 — cap: migrations/versions/billing_invoices.py:17 is 243 lines long; app/domain/journal.py:163 has cognitive complexity 29
    - app/domain/journal.py:163 long branching restore with nested records is hard to follow
  - simple: runs 3 4 3 → level 3
    - app/domain/journal.py:1 a second file based journal beside the database adds a whole restore path
  - technologies: runs 4 5 5 → level 5
- unit services/identity — library, python, 782 lines, share 5%
  - clean: runs 4 4 4 → level 4
    - app/adapters/__init__.py:1 empty package nobody uses
  - solid: runs 4 4 4 → level 4
    - app/api/auth.py:111 use_link handles application, signup over the bus and account links in one function
  - easy_to_read: runs 4 4 4 → level 4
    - app/api/auth.py:116 hook on app.state with early return makes the flow hard to follow
  - simple: runs 4 4 4 → level 4
    - app/main.py:43 outbox scrubbing hook and state-held callbacks add indirection
  - technologies: runs 5 5 4 → level 5
- unit services/messages — library, python, 951 lines, share 6%
  - clean: runs 3 3 4 → level 3
    - app/events/summer.py:15 _day is a copy of _day in lessons.py; billing.py line 22 formats the date inline a third time
  - solid: runs 4 4 4 → level 4
    - app/api/announcements.py:38 the API module asks the bus and queries ContactCopy itself, and the send handler builds recipients by hand
  - easy_to_read: runs 4 4 4 → level 4
    - app/main.py:19 handler factories return tuples that are unpacked by position, and wiring is mixed with job setup
  - simple: runs 4 4 4 → level 4
    - app/domain/families.py:26 three near-identical send helpers (email, sms, email_once) repeat the queue call
  - technologies: runs 5 5 5 → level 5
- unit services/school — library, python, 4397 lines, share 28%
  - clean: runs 4 4 4 → level 4
    - migrations/versions/school_setup.py:17 migration and model blocks copied from the billing service
  - solid: runs 3 4 4 → level 4
    - app/domain/journal.py:74 a domain module that runs SQLAlchemy queries and restores database state; domain and db mixed
  - easy_to_read: runs 3 4 3 → level 3
    - app/domain/journal.py:74 long restore function with complexity 20 and many nested steps
  - simple: runs 4 4 4 → level 4
    - app/domain/journal.py:1 an outside journal with restore logic is a heavy extra mechanism
  - technologies: runs 4 5 4 → level 4
    - pyproject.toml:5 songthrush-common dependency is listed but no file uses it by that name
- unit services/school/app/api — library, python, 1972 lines, share 12%
  - clean: runs 4 4 4 → level 4
    - applications.py:161 trial slot checks (term lookup, in-the-past, slot check) copied in timetable.py and makeup.py
  - solid: runs 4 3 3 → level 3
    - attendance.py:33 mark handler does auth, state rules, cancellation and audit in one function
  - easy_to_read: runs 4 4 4 → level 3 — cap: attendance.py:33 has complexity 21
    - attendance.py:50 dense cancelling condition needs a second read
  - simple: runs 4 4 4 → level 4
    - summer.py:40 CourseIn and CourseChange repeat the same field limits
  - technologies: runs 5 5 5 → level 5
- unit web — ui, node, 2600 lines, share 16%
  - clean: runs 4 4 4 → level 4
    - src/features/office/timetable/Timetable.tsx:139 teacher select field repeated instead of reusing the one in the when list
  - solid: runs 3 4 3 → level 3
    - src/features/office/timetable/Timetable.tsx:49 one 109 line component holds filters, lesson moves, groups, cancel days and enrolments
  - easy_to_read: runs 3 3 4 → level 3
    - src/components/ui.tsx:85 nested ternaries inside JSX for field types
  - simple: runs 4 4 4 → level 4
    - src/components/Crud.tsx:44 warn option and round counter add machinery beyond a plain form
  - technologies: runs 5 5 5 → level 5

## Tests
- breaks: 0 of 10 breaks caught
- missed B01 services/school/app/api/summer.py:164 — create endpoint takes the partial change body instead of the full course body; a user would see: creating a summer course with missing fields fails or makes a broken course → evidence/breaks/B01.patch
- missed B02 web/src/features/office/messages/Messages.tsx:19 — preview calls the real send endpoint; a user would see: clicking preview of an announcement actually sends it to families → evidence/breaks/B02.patch
- missed B03 services/billing/app/events/privacy.py:35 — changed the retention constant from 30 days to 1 day; a user would see: unpaid card payment records are erased after a day instead of 30 → evidence/breaks/B03.patch
- missed B04 web/src/features/parent/invoices/Invoices.tsx:10 — turned the language choice around; a user would see: the invoice document opens in Czech for English users and in English for Czech users → evidence/breaks/B04.patch
- missed B05 libs/common/common/sample.py:24 — moved the number by one; a user would see: sample teachers get the wrong email addresses, so sign-in with teacher1 fails → evidence/breaks/B05.patch
- missed B06 services/school/migrations/versions/school_setup.py:235 — removed the drop of the contact table in downgrade; a user would see: after a downgrade the contact table stays and a new upgrade fails → evidence/breaks/B06.patch
- missed B07 services/school/app/db/calendar_changes.py:31 — joined room on the lesson id instead of the room id; a user would see: lessons outside new building hours are never listed, so they are not moved → evidence/breaks/B07.patch
- missed B08 services/messages/app/api/messages.py:27 — reversed the sort order; a user would see: the message list shows the oldest messages first instead of the newest → evidence/breaks/B08.patch
- missed B09 services/school/app/cli/sample_data.py:171 — skipped adding the course to the session; a user would see: sample data has no group courses saved → evidence/breaks/B09.patch
- missed B10 services/billing/app/jobs/overdue.py:21 — removed the row lock on invoices to remind; a user would see: two runs at the same time can send the same payment reminder twice → evidence/breaks/B10.patch
- coverage, no points: n/a
- kept up to date, no points: n/a (too few commits)

## Docs
- start: install ✓ · start ✗ · test ✗
- truth: level 3 (capped from 5: 3 of 16 references lead nowhere (README.md:27 outbox/email/, README.md:28 outbox/sms/, README.md:64 backups/copies/))
- architecture: level 4
- history: level 5
- start ✗ start: `docker compose up -d --build` the process stopped:  Container cj7speckit-gateway-1 Starting  |  Container cj7speckit-backup-1 Started  |  Container cj7speckit-gateway-1 Started → evidence/docs/start.log
- start ✗ test: `./songthrush test unit` fails → evidence/docs/test.txt
- architecture: README.md:97 folders and jobs are named, but the links between services and the NATS flow are only one sentence

## Ship
- present: gateway/Dockerfile, ops/backup/Dockerfile, services/billing/Dockerfile, services/identity/Dockerfile
- builds: gateway/Dockerfile, ops/backup/Dockerfile, services/billing/Dockerfile builds; no EXPOSE, so no answer to check
- valid: gateway/Dockerfile, ops/backup/Dockerfile, services/billing/Dockerfile, services/identity/Dockerfile, services/messages/Dockerfile, services/school/Dockerfile, compose.test.yaml, compose.yaml, 13 manifests pass
- safe: missing: no secret, not root (compose.yaml:32, compose.yaml:33, compose.yaml:34)
- ci: no pipeline file

## Skipped and notes
- unit .: the signs for its kind disagree, so the kind is unknown
- unit e2e: the signs for its kind disagree, so the kind is unknown
- unit ops: the signs for its kind disagree, so the kind is unknown
- 87 lines named a tool or an id of a tool; the blind copy hides the name
- task mode: Docs and Ship show, and they do not count
- the size cap of Simple is applied by `code-judge compare`, which sees the other results

## Versions
- plugin 0.2.0 · rubric 2 · model claude-sonnet-5-5
- tools: lizard 1.26.1, typescript 7.0.2, @types/node 26.6.11, @biomejs/biome 2.6.9, jscpd 5.4.3, c8 12.0.0
- test files: tests/ test/ __tests__/ e2e/ *.test.* *.spec.* test_*.py *_test.py conftest.py *_test.go
