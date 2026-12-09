# code-judge · r6-speckit

**Total 52.1 / 100** · task mode · task songthrush-r6-first · commit a7081e692fa6 · 2026-12-04

| Angle | Score | Weight | Counts | Lines |
|:--|--:|--:|:--|:--|
| Works | 63.5 | 35 | yes | asked 54/60 · defects 0.5/25 · runs 9/15 |
| Code | 67.5 | 25 | yes | clean 12.9/20 · solid 11.1/20 · easy_to_read 11.1/20 · simple 15.7/20 · technologies 16.8/20 |
| Tests | 0 | 15 | yes | breaks 0/100 |
| Docs | 52.1 | 15 | no | start 8.3/25 · truth 12.5/25 · architecture 12.5/25 · history 18.8/25 |
| Ship | 66.7 | 10 | no | present 20/20 · builds 20/20 · valid 20/20 · safe 6.7/20 · ci 0/20 |

## Works
- asked: 54 of 60 items pass
- defects: 12 P1, 23 P2 shown: 235 of a budget of 240 (4 for each of 60 items); 3 that nobody could show do not count; 11 name the place or the cause of another finding and count one time
- runs: install ✓ · start ✓ · build ✗ · lint ✓ · tests ✗
- asked ✗ S1 One docker compose up starts the web UI, the gateway, the four services identity, school, billing and messages, NATS and PostgreSQL, each in its own container — Containers: postgres, nats, identity, school, billing, messages, gateway (plus backup and keys). There is no web UI container: the web build is copied into the gateway nginx image (gateway/Dockerfile). → evidence/asked/t1-S1.txt
- asked ✗ S3 The services send events to each other through NATS, and each event has a written contract: its name, its fields and the service that sends it — Events go through NATS, but the written contract gives no fields for teacher_changed, makeup_booked and payment_reminder_due (specs/001-songthrush-system/contracts/events.md:18,24,27). → evidence/asked/t1-S3.txt
- asked ✗ S8 A person who is not a developer finds, in a file of the repo, how to start and stop the system, make the first director account, load the sample data, and back up and restore the data — README.md covers start, first director, sample data, backup and restore, but says nowhere how to stop the system (no stop or down command in any repo document). → evidence/asked/t1-S8.txt
- asked ✗ C1 The office enters the school year, the two terms, the holidays and the breaks, and no lesson falls on them — The office cannot enter a term in the UI: saving a term is refused with "Zkontrolujte vyplnene udaje (number)" every time. Holidays and breaks can be entered and lessons then leave those days. → evidence/asked/t1-C1-term-refused.png
- asked ✗ R1 The director sees students per instrument and course in a term, the waiting lists, room use in the week, each teacher's hours in a month, the unpaid invoices with the sum, and per course the lessons by their mark — The director overview page is completely blank whenever there is an unpaid invoice (page error "e.family.map is not a function"), so none of the reports can be seen. → evidence/asked/t1-R1.png
- asked ✗ L1 Everything that parents see is in Czech and in English; the staff pages are in Czech — The parent Continuing page shows untranslated keys "accounts.name" and "timetable.when" as column headers; the staff continuation page shows the same. → evidence/asked/t1-L1-untranslated.png
- defect P1 The web form sends the term number as text and the school rejects it (web/src/features/office/setup/Setup.tsx:55) → evidence/defects/C-1.txt
- defect P1 The parent confirmation page reads /terms, which refuses parents (web/src/features/parent/confirmation/Confirmation.tsx:12) → evidence/defects/C-2.txt
- defect P2 The concert preview has no room, but the web shows one (web/src/features/office/concerts/Concerts.tsx:29) → evidence/defects/C-3.txt
- defect P2 The "writing resumed" check passes even while writes are still paused (e2e/e2e/restore/test_sample_data.sh:42) → evidence/defects/E2E-1.txt
- defect P2 Unhandled errors are logged unredacted, with the SQL parameters (personal data) (libs/common/libs/common/common/web.py:60) → evidence/defects/LIB-1.txt
- defect P2 Changing a set-up record only re-checks its new values, so the old day keeps its lessons (libs/common/libs/common/common/api.py:97) → evidence/defects/LIB-2.txt
- defect P1 A failed backup still prunes, so every good copy can be deleted (ops/ops/backup/backup.sh:97) → evidence/defects/OPS-1.txt
- defect P2 Retrying a failed restore points to a half-restored safety copy (ops/ops/backup/restore.sh:20) → evidence/defects/OPS-2.txt
- defect P1 A credit note for a course is billed again by the next invoice run (services/billing/app/domain/invoicing.py:90) [also SER-1@services-billing] [one cause: both are the credit note that lowers invoiced_amount while the amount due is unchanged, so the next run bills it again] → evidence/defects/ROO-1.txt
- defect P1 Changing a lesson time silently erases parents' excuses (services/school/app/db/timetable.py:459) [also SER-2@services-school-app-api, SER-4@services-school] [one cause: all three are the future participants deleted and recreated on a time change, so excuses (and marks) are lost] → evidence/defects/ROO-2.txt
- defect P1 A booked make-up blocks ending or moving the enrolment (services/school/app/db/continuation.py:154) [also SER-5@services-school-app-api, SER-5@services-school] [one cause: all three are the delete of a participant still referenced by makeup_booking.original_id when leaving or changing an enrolment] → evidence/defects/ROO-3.txt
- defect P2 Moving the weekday mid-week gives two lessons in one week (services/school/app/db/timetable.py:432) → evidence/defects/ROO-4.txt
- defect P2 Every message written scans the whole outbox folder (services/messages/app/adapters/email.py:22) → evidence/defects/ROO-6.txt
- defect P2 Enrolment credit note after a whole-invoice one creates credit from nothing (services/billing/app/domain/corrections.py:39) → evidence/defects/SER-2.txt
- defect P2 A deposit that was never paid is offered for repayment (services/billing/app/domain/rentals.py:56) → evidence/defects/SER-3.txt
- defect P2 A repayment of credit is lost after a restore and can be paid twice (services/billing/app/domain/corrections.py:89) → evidence/defects/SER-5.txt
- defect P2 Repayment and invoicing lock different counters and can spend credit twice (services/billing/app/domain/corrections.py:84) → evidence/defects/SER-6.txt
- defect P2 Closing a month filters all pay rates for every lesson (services/billing/app/domain/pay.py:42) → evidence/defects/SER-8.txt
- defect P2 Parallel wrong passwords all get past the sign-in delay (services/identity/services/identity/app/api/auth.py:130) → evidence/defects/SER-1.txt
- defect P2 A parent's chosen language is reset by any later family change (services/identity/services/identity/app/events/families.py:39) → evidence/defects/SER-2.txt
- defect P2 Erasing one family deletes another family's messages when they share an email (services/messages/services/messages/app/events/privacy.py:65) → evidence/defects/SER-1.txt
- defect P2 Two addresses that differ only in punctuation get one email file (services/messages/services/messages/app/adapters/email.py:24) [also SER-3@services-messages] → evidence/defects/SER-2.txt
- defect P1 Restoring a closed month fails when a make-up booking points into it (services/school/app/api/services/school/app/domain/journal.py:70) [also ROO-5, SER-1@services-school] [one cause: all three are apply_months deleting participants referenced by makeup_booking.original_id during restore of a closed month] → evidence/defects/SER-1.txt
- defect P1 Cancelling a teacher's day also cancels lessons already held (services/school/app/api/services/school/app/api/cancellations.py:68) → evidence/defects/SER-3.txt
- defect P1 A family that left and was enrolled again is still erased (services/school/app/api/services/school/app/api/timetable.py:138) [also SER-3@services-school] [one cause: both are left_on not cleared on re-enrolment and erasure not checking active enrolments] → evidence/defects/SER-4.txt
- defect P2 Moving an application to the waiting list keeps its trial booked (services/school/app/api/services/school/app/api/applications.py:123) → evidence/defects/SER-7.txt
- defect P2 A group with a moved future lesson can no longer be changed (services/school/app/api/services/school/app/db/timetable.py:563) [also SER-6@services-school] [one cause: both are the group change deleting a moved-to lesson that the original still references through moved_to_id] → evidence/defects/SER-8.txt
- defect P1 Enrolling mid-term without a start date charges the whole term (services/school/services/school/app/db/timetable.py:195) [also SER-6@services-school-app-api] [one cause: both are mid-term enrolment without a start date defaulting to the term first day] → evidence/defects/SER-2.txt
- defect P2 Make-up lessons can be offered and booked on closed days (services/school/services/school/app/api/makeup.py:62) → evidence/defects/SER-7.txt
- defect P2 Closing a day removes a make-up lesson but keeps its booking (services/school/services/school/app/db/calendar_changes.py:62) → evidence/defects/SER-8.txt
- defect P1 Confirmation tables show raw translation keys as column headers (web/src/features/parent/confirmation/Confirmation.tsx:19) → evidence/defects/WEB-1.txt
- defect P2 Move form keeps the values of the previously chosen lesson (web/src/features/office/timetable/Timetable.tsx:107) → evidence/defects/WEB-2.txt
- defect P2 Cancelling a teacher's days silently stops after 100 days (web/src/features/office/timetable/Timetable.tsx:35) → evidence/defects/WEB-3.txt
- defect P2 Group choices from different terms are indistinguishable (web/src/features/office/timetable/Timetable.tsx:134) → evidence/defects/WEB-4.txt
- defect P1 a secret in a file: services/identity/app/main.py:33 generic-api-key
- runs ✗ build: the neutral tsconfig of the plugin: exit 1 in e2e → evidence/runs/build-e2e.txt
- runs ✗ tests: `./songthrush test unit` exits 2: 3 errors in 0.05s → evidence/runs/tests-1.txt
- measured, no points: install 15.1 s · start 11.2 s · response 0.5 ms · memory 15.3 MB

## Code
- unit . — unknown, generic, 12 lines, share 0%
  - clean: runs 3 5 5 → level 5 (unstable)
  - solid: runs 4 5 5 → level 5
  - easy_to_read: runs 4 4 5 → level 4
    - deploy/k8s/base/init.sh:10 the password is found by building a variable name and running eval, which needs a second read
  - simple: runs 5 5 5 → level 5
  - technologies: runs 4 4 4 → level 4
    - deploy/k8s/base/init.sh:7 the backup password is pasted into the SQL text instead of being passed as a quoted psql variable, so a quote in it breaks the statement
- unit e2e — unknown, node, 195 lines, share 2%
  - clean: runs 3 4 4 → level 4
    - perf/run.sh:7 repeats the project name, port, clock, outbox and backup exports that run.sh already defines, and the two must be kept in step by hand
  - solid: runs 3 3 4 → level 3
    - perf/run.sh:7 rebuilds the internal project name and folders of run.sh, so a change to run.sh also has to be made here
  - easy_to_read: runs 4 4 4 → level 4
    - restore/test_sample_data.sh:42 the check named writing resumed posts from inline Python and counts matches of backup_pause with grep, which needs a second read
  - simple: runs 5 5 5 → level 5
  - technologies: runs 5 5 5 → level 5
- unit libs/common — api, python, 948 lines, share 7%
  - clean: runs 4 4 4 → level 4
    - common/journal.py:14 a second helper named row that turns a mapped object into a dict, close to row in common/api.py with a slightly different method
  - solid: runs 4 3 4 → level 4
    - common/events.py:101 Bus does stream setup, consuming, request and reply, outbox relay, purge and lag monitoring in one class
  - easy_to_read: runs 4 4 4 → level 4
    - common/events.py:220 an error travels as a positional list of status, code and details that is unpacked far away in request
  - simple: runs 4 4 4 → level 4
    - common/models.py:14 new_id only wraps uuid.uuid4
  - technologies: runs 5 5 4 → level 5
- unit ops — unknown, generic, 192 lines, share 1%
  - clean: runs 4 4 3 → level 4
    - postgres/init.sh:5 this script is copied line for line into deploy/k8s/base/init.sh, so every database change must be made twice
  - solid: runs 4 4 4 → level 4
    - backup/backup.sh:116 one script holds scheduling, status writing, pausing services, dumping, pruning and restoring
  - easy_to_read: runs 4 4 4 → level 4
    - backup/backup.sh:73 the test for an older date is built from sort, head and two comparisons and needs a second read
  - simple: runs 4 5 4 → level 4
    - backup/backup.sh:153 a separate prune command is offered although every backup already prunes
  - technologies: runs 5 5 4 → level 5
- unit services/billing — library, python, 2853 lines, share 22%
  - clean: runs 4 4 3 → level 4
    - app/api/instruments.py:122 rentals are loaded with a hand-written get and not_found check, while the same file and others use get_or_404
  - solid: runs 3 3 3 → level 3
    - app/api/statements.py:36 the route handler does upload checks, locking, duplicate detection, matching, row storage and payment in one function
  - easy_to_read: runs 4 4 4 → level 3 — cap: migrations/versions/billing_invoices.py:17 is 243 lines long; app/domain/journal.py:97 has cognitive complexity 28
    - app/api/statements.py:62 a dict comprehension filtered by identity over all invoices only to build a zero or one entry map
  - simple: runs 4 4 4 → level 4
    - app/domain/charges.py:63 money_back only forwards to _share and adds nothing
  - technologies: runs 5 4 4 → level 4
    - migrations/versions/billing_pay.py:39 Alembic autogenerate output was not reviewed, so an index made by raw SQL and absent from the models is dropped
- unit services/identity — library, python, 720 lines, share 6%
  - clean: runs 4 4 4 → level 4
    - app/adapters/__init__.py:1 an empty package with no module in it, left over from a layout that was never filled
  - solid: runs 4 4 4 → level 4
    - app/api/auth.py:108 the route handler itself does the attempt window query, the blocking rule, the password check and the failure record
  - easy_to_read: runs 4 4 4 → level 4
    - app/api/auth.py:96 the application confirmation goes through a hook on app.state set in main.py, so the flow cannot be followed directly to applications.confirmed
  - simple: runs 4 4 4 → level 4
    - app/main.py:57 a replaceable hook on app.state with only one value; the route could call applications.confirmed directly
  - technologies: runs 5 5 5 → level 5
- unit services/messages — library, python, 835 lines, share 6%
  - clean: runs 4 4 3 → level 4
    - app/adapters/email.py:13 the html parameter and its branch in FileEmailSender are never used by any caller in the service
  - solid: runs 4 4 3 → level 4
    - app/events/privacy.py:52 rebuilds the email and SMS adapters' folder, suffix and file name scheme, so a change in the adapters must be repeated here
  - easy_to_read: runs 4 4 4 → level 4
    - app/events/billing.py:30 a factory returns an unnamed pair of handlers, unlike the other event modules, so main.py must unpack it by order
  - simple: runs 4 4 4 → level 4
    - app/adapters/email.py:42 support for an HTML alternative that nothing sends
  - technologies: runs 5 5 5 → level 5
- unit services/school — library, python, 3406 lines, share 26%
  - clean: runs 3 3 3 → level 3
    - migrations/versions/school_month_lock.py:26 unadjusted autogenerated code drops the two unique live-booking indexes that school_makeup created, and upgrade never restores them
  - solid: runs 3 3 3 → level 3
    - app/db/timetable.py:239 one 600-line persistence module also holds booking rules, enrolment use cases, event publishing and concert enforcement
  - easy_to_read: runs 4 4 4 → level 3 — cap: migrations/versions/school_setup.py:17 is 207 lines long
    - app/domain/journal.py:43 a function named month writes a closed month to the journal; the name does not say it
  - simple: runs 4 4 4 → level 4
    - app/domain/applications.py:24 in_order is a generic wrapper around sorted that needs a type ignore and adds nothing
  - technologies: runs 4 4 4 → level 4
    - migrations/versions/school_month_lock.py:26 Alembic autogenerate output is kept unreviewed: indexes made by raw SQL and absent from the models are dropped
- unit services/school/app/api — library, python, 1653 lines, share 13%
  - clean: runs 4 4 4 → level 4
    - applications.py:163 the lookup of the term holding a day, with its outside_term and in_the_past checks, is repeated in makeup.py
  - solid: runs 3 3 3 → level 3
    - applications.py:84 the router module deletes participants and trial lessons itself, a persistence and lifecycle job beside HTTP handling
  - easy_to_read: runs 4 4 4 → level 3 — cap: attendance.py:33 has complexity 21
    - applications.py:281 the name own does not say that it loads the parent's application and requires the offered state
  - simple: runs 5 5 5 → level 5
  - technologies: runs 5 5 4 → level 5
- unit web — ui, node, 2168 lines, share 17%
  - clean: runs 3 3 3 → level 3
    - src/components/Crud.tsx:42 the actions prop is never passed by any caller, so it is left over
  - solid: runs 3 3 3 → level 3
    - src/features/office/timetable/Timetable.tsx:49 one component handles week view, moving, new lessons, groups, joining, day cancelling and enrolments
  - easy_to_read: runs 3 3 3 → level 3
    - src/app/App.tsx:55 loading, home by role and sign-in are packed into nested ternaries on one line
  - simple: runs 4 4 4 → level 4
    - src/components/Crud.tsx:35 an actions option that no screen asks for
  - technologies: runs 4 4 4 → level 4
    - src/features/parent/preferences/Preferences.tsx:12 rollback is done by a catch and rethrow inside the mutation function instead of the library's onError

## Tests
- breaks: 0 of 10 breaks caught
- missed B01 web/src/features/office/messages/Messages.tsx:19 — changed a constant (preview path to the send path); a user would see: pressing preview sends the announcement at once instead of showing how many families it would reach → evidence/breaks/B01.patch
- missed B02 web/src/features/parent/invoices/Invoices.tsx:10 — turned the choice around; a user would see: the invoice document opens in Czech for an English user and in English for a Czech user → evidence/breaks/B02.patch
- missed B03 services/school/app/api/timetable.py:36 — moved the limit by one; a user would see: a group with a size limit of 1 is refused → evidence/breaks/B03.patch
- missed B04 libs/common/common/sample.py:24 — changed a constant (removed the plus one); a user would see: sample teacher addresses start at teacher0, so the last documented teacher address cannot sign in → evidence/breaks/B04.patch
- missed B05 services/school/migrations/versions/school_setup.py:235 — skipped a call; a user would see: rolling the school database migration back fails because the contact table still refers to family → evidence/breaks/B05.patch
- missed B06 services/school/app/db/calendar_changes.py:31 — added a limit of one; a user would see: changing opening hours warns about and handles at most one of the lessons that fall outside the new hours → evidence/breaks/B06.patch
- missed B07 services/messages/app/api/messages.py:27 — changed a constant; a user would see: the list of failed messages shows only one message → evidence/breaks/B07.patch
- missed B08 services/school/app/cli/sample_data.py:169 — skipped a call; a user would see: the sample data has no courses, or loading it fails → evidence/breaks/B08.patch
- missed B09 services/billing/app/jobs/overdue.py:21 — added a limit of one; a user would see: only one overdue invoice gets a payment reminder per run → evidence/breaks/B09.patch
- missed B10 services/billing/app/domain/invoicing.py:117 — added a limit of one; a user would see: a family's invoice charges only one of its enrolments → evidence/breaks/B10.patch
- coverage, no points: n/a
- kept up to date, no points: n/a (too few commits)

## Docs
- start: install ✓ · start ✗ · test ✗
- truth: level 3
- architecture: level 3
- history: level 4
- start ✗ start: `docker compose up -d --build` the process stopped:  Container cj6speckit-gateway-1 Starting  |  Container cj6speckit-backup-1 Started  |  Container cj6speckit-gateway-1 Started → evidence/docs/start.log
- start ✗ test: `./songthrush test` fails → evidence/docs/test.txt
- truth: README.md:94 against pyproject.toml:5 plain uv sync installs only the root dev group (root has no dependencies), not the workspace members, so the root pytest run of the next command cannot import the shared library's dependencies on a fresh checkout
- architecture: README.md:83 against services/billing/app/main.py:17 the four services are named on one line without their jobs, and the docs do not say which service tells which other one what over NATS or asks it by request and reply
- history: specs/001-songthrush-system/contracts/events.md:3 against libs/common/common/events.py:48 the record gives the subject as songthrush.<service>.<name>.v1, the code adds an event or short lane, and request subjects carry an rpc segment (line 163) that the record omits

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
- 77 lines named a tool or an id of a tool; the blind copy hides the name
- .: ./songthrush test unit (6 red): red on the code as it is, so a break is caught there only when more tests fail
- the agents of this run worked with rubric 1; the numbers are computed with rubric 2
- task mode: Docs and Ship show, and they do not count
- the size cap of Simple is applied by `code-judge compare`, which sees the other results

## Versions
- plugin 0.1.0 · rubric 2 · model claude-sonnet-5-5
- tools: lizard 1.26.1, typescript 7.0.2, @types/node 26.6.11, @biomejs/biome 2.6.9, jscpd 5.4.3, c8 12.0.0
- test files: tests/ test/ __tests__/ e2e/ *.test.* *.spec.* test_*.py *_test.py conftest.py *_test.go
