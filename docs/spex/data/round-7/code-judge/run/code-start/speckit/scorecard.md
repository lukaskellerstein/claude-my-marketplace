# code-judge · r7-speckit-start

**Not complete: Works, Tests did not run in full. The total is not final.**

**Total 73.8 / 100** · task mode · task songthrush-r7 · commit a7081e692fa6 · 2026-12-09

| Angle | Score | Weight | Counts | Lines |
|:--|--:|--:|:--|:--|
| Works | n/a | 35 | yes | asked n/a/60 · defects n/a/25 · runs n/a/15 |
| Code | 73.8 | 25 | yes | clean 15/20 · solid 12.8/20 · easy_to_read 11.1/20 · simple 15/20 · technologies 19.9/20 |
| Tests | n/a | 15 | yes | breaks n/a/100 |
| Docs | n/a | 15 | no | start n/a/25 · truth n/a/25 · architecture n/a/25 · history n/a/25 |
| Ship | n/a | 10 | no | present n/a/20 · builds n/a/20 · valid n/a/20 · safe n/a/20 · ci n/a/20 |

## Works
- asked: the checklist did not run
- defects: no reviewer ran
- runs: `code-judge runs` did not run

## Code
- unit . — unknown, generic, 12 lines, share 0%
  - clean: runs 5 5 5 → level 5
  - solid: runs 5 5 5 → level 5
  - easy_to_read: runs 4 4 4 → level 4
    - deploy/k8s/base/init.sh:10 eval with indirect variable name needs a second read
  - simple: runs 5 5 5 → level 5
  - technologies: runs 5 5 5 → level 5
- unit e2e — unknown, node, 195 lines, share 2%
  - clean: runs 4 4 4 → level 4
    - perf/run.sh:7 the env block of run.sh and restore/lib.sh is written a third time here
  - solid: runs 4 4 4 → level 4
    - restore/test_sample_data.sh:20 one script does two jobs: sample data and backups
  - easy_to_read: runs 4 4 4 → level 4
    - restore/test_sample_data.sh:21 eventually_copy name says nothing; it waits for a backup
  - simple: runs 4 4 4 → level 4
    - restore/test_restore.sh:50 fixed sleeps in place of waiting for a condition add noise
  - technologies: runs 5 5 4 → level 5
- unit libs/common — api, python, 948 lines, share 7%
  - clean: runs 4 4 4 → level 4
    - common/clock.py:35 prague_date is used only by a test, not by any service
  - solid: runs 4 4 3 → level 4
    - common/events.py:101 Bus does registration, NATS connection, relay, consuming, rpc and lag reporting in one class
  - easy_to_read: runs 4 4 4 → level 4
    - common/events.py:307 lagging is dense with nested loops and NATS details, needs a second read
  - simple: runs 4 4 4 → level 4
    - common/events.py:113 before_send and after_send hook dicts add extra indirection to the bus
  - technologies: runs 5 5 4 → level 5
- unit ops — unknown, generic, 192 lines, share 1%
  - clean: runs 4 4 4 → level 4
    - postgres/init.sh:1 copy of deploy/k8s/base/init.sh, 16 lines duplicated
  - solid: runs 4 4 4 → level 4
    - backup/backup.sh:143 one script holds scheduling, dumping, pruning, status and restore
  - easy_to_read: runs 4 4 4 → level 4
    - backup/backup.sh:73 prune date comparison via sort and head needs a second read
  - simple: runs 4 4 4 → level 4
    - backup/backup.sh:47 pending check parses JSON by string matching on the whole body
  - technologies: runs 5 4 4 → level 4
    - backup/backup.sh:134 stat -c and date -d are GNU only, fragile in a plain sh script
- unit services/billing — library, python, 2853 lines, share 22%
  - clean: runs 4 4 4 → level 4
    - app/domain/invoicing.py:63 lock_counter and next_number both compute the year and lock the same row twice
  - solid: runs 4 4 3 → level 4
    - app/domain/journal.py:97 apply restores invoices, credit notes and months and publishes events in one function
  - easy_to_read: runs 4 4 4 → level 3 — cap: migrations/versions/billing_invoices.py:17 is 243 lines long; app/domain/journal.py:97 has cognitive complexity 28
    - app/domain/journal.py:97 long apply function with branching by record kind, needs a second read
  - simple: runs 4 4 4 → level 4
    - app/domain/invoicing.py:63 separate lock step before the locked get adds a needless second query
  - technologies: runs 5 5 5 → level 5
- unit services/identity — library, python, 720 lines, share 6%
  - clean: runs 4 4 4 → level 4
    - app/cli/director.py:20 account lookup by kind=staff and email repeated in several modules
  - solid: runs 3 3 4 → level 3
    - app/api/auth.py:108 route handler holds throttling and credential logic and opens its own transaction
  - easy_to_read: runs 4 4 4 → level 4
    - app/api/auth.py:96 use_link hook and application_confirmed branch hidden in app.state, needs a second read
  - simple: runs 4 4 4 → level 4
    - app/events/applications.py:13 closure factories and app.state hook add indirection
  - technologies: runs 5 5 5 → level 5
- unit services/messages — library, python, 835 lines, share 6%
  - clean: runs 4 4 4 → level 4
    - app/events/billing.py:22 date format copied from _day in lessons.py
  - solid: runs 4 4 4 → level 4
    - app/events/signin.py:18 builds and stores a Message itself and sends at once, bypassing the queue pipeline
  - easy_to_read: runs 4 4 4 → level 4
    - app/events/lessons.py:18 cancelled mixes lines, same-day filter, email and sms in one nested function
  - simple: runs 4 4 4 → level 4
    - app/domain/families.py:63 email_once is a near copy of email, with a long positional list
  - technologies: runs 5 4 5 → level 5
- unit services/school — library, python, 3406 lines, share 26%
  - clean: runs 4 4 4 → level 4
    - migrations/versions/school_setup.py:12 tables copied from the billing and identity migrations
  - solid: runs 3 4 3 → level 3
    - app/db/timetable.py:1 one 625-line module holds locking, rule checks, lesson building, enrolling, moving groups and releasing
  - easy_to_read: runs 4 4 3 → level 3 — cap: migrations/versions/school_setup.py:17 is 207 lines long
    - app/domain/journal.py:74 long dense function with nested conditions needs a second read
  - simple: runs 4 4 4 → level 4
    - app/db/continuation.py:16 term, group, offer and lapse logic spread over several layers
  - technologies: runs 4 5 5 → level 5
- unit services/school/app/api — library, python, 1653 lines, share 13%
  - clean: runs 4 4 4 → level 4
    - services/school/app/api/applications.py:48 a block copied in timetable.py and another in makeup.py
  - solid: runs 3 4 3 → level 3
    - services/school/app/api/attendance.py:33 route handler holds permission, state rules, excuse logic, cancellation and audit in one function
  - easy_to_read: runs 4 4 4 → level 3 — cap: attendance.py:33 has complexity 21
    - services/school/app/api/lessons.py:31 listing_of is 80 lines and mixes role filtering, queries and shaping
  - simple: runs 4 4 4 → level 4
    - services/school/app/api/lessons.py:115 role-dependent branches inside one listing function add paths
  - technologies: runs 5 5 5 → level 5
- unit web — ui, node, 2168 lines, share 17%
  - clean: runs 4 4 4 → level 4
    - src/features/office/applications/Applications.tsx:44 the pairs helper and Named type are copied in Applications, Offers and Timetable
  - solid: runs 4 4 3 → level 4
    - src/features/office/timetable/Timetable.tsx:49 one component holds six forms, week view, move flow and lists
  - easy_to_read: runs 4 4 4 → level 3 — cap: src/features/office/timetable/Timetable.tsx:49 is 109 lines long
    - src/app/App.tsx:55 nested ternary in one long route element
  - simple: runs 4 4 4 → level 4
    - src/features/office/home/Home.tsx:12 four near-identical lagging queries listed by hand next to a SERVICES list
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
- unit e2e: the signs for its kind disagree, so the kind is unknown
- unit ops: the signs for its kind disagree, so the kind is unknown
- 77 lines named a tool or an id of a tool; the blind copy hides the name
- task mode: Docs and Ship show, and they do not count
- the size cap of Simple is applied by `code-judge compare`, which sees the other results

## Versions
- plugin 0.2.0 · rubric 2 · model claude-sonnet-5-5
- tools: lizard 1.26.1, typescript 7.0.2, @types/node 26.6.11, @biomejs/biome 2.6.9, jscpd 5.4.3, c8 12.0.0
- test files: tests/ test/ __tests__/ e2e/ *.test.* *.spec.* test_*.py *_test.py conftest.py *_test.go
