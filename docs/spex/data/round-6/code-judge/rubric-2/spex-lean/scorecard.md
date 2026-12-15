# code-judge · r6-spex-lean

**Total 75.4 / 100** · task mode · task songthrush-r6-first · commit c688e881a916 · 2026-12-04

| Angle | Score | Weight | Counts | Lines |
|:--|--:|--:|:--|:--|
| Works | 85 | 35 | yes | asked 58/60 · defects 12/25 · runs 15/15 |
| Code | 65.2 | 25 | yes | clean 13.8/20 · solid 10.1/20 · easy_to_read 10.1/20 · simple 16.2/20 · technologies 15.1/20 |
| Tests | 70 | 15 | yes | breaks 70/100 |
| Docs | 45.8 | 15 | no | start 8.3/25 · truth 12.5/25 · architecture 6.3/25 · history 18.8/25 |
| Ship | 66.7 | 10 | no | present 20/20 · builds 20/20 · valid 20/20 · safe 6.7/20 · ci 0/20 |

## Works
- asked: 58 of 60 items pass
- defects: 6 P1, 13 P2 shown: 125 of a budget of 240 (4 for each of 60 items); 1 that nobody could show do not count; 5 name the place or the cause of another finding and count one time
- runs: install ✓ · start ✓ · build ✓ · lint ✓ · tests ✓
- asked ✗ S3 The services send events to each other through NATS, and each event has a written contract: its name, its fields and the service that sends it — Events go through NATS, but there is no complete written contract: parent.invite (backend/school/joining.py:116, handled at backend/identity/handlers.py:44) is in no spec or document; other events appear only as scattered build notes in specs, some without fields (course.saved) → backend/school/joining.py:116
- asked ✗ L1 Everything that parents see is in Czech and in English; the staff pages are in Czech — Parent pages work in Czech and English, but staff pages are not all Czech: the director numbers page lists instruments as cello, drums, flute, guitar, piano, singing, violin; and after English is chosen on a parent page, staff pages in that browser show English text (choose, Nothing here) → evidence/asked/t1-L1-numbers.png
- defect P1 A missing price in a draft rebuild stops all billing events for good (backend/billing/invoicing.py:340) [also ROO-1] [one cause: both are new_charge calling make_draft without catching PriceMissing, so place.saved fails forever and blocks the consumer] → evidence/defects/BAC-1.txt
- defect P1 Sibling discount is lost when the dearer sibling joins after invoicing (backend/billing/invoicing.py:151) [also ROO-6] [one cause: both are the sibling discount not computed again when a dearer sibling joins after the term invoice] → evidence/defects/BAC-2.txt
- defect P2 A place with a future end date frees its seat at once (backend/school/timetable.py:150) → evidence/defects/BAC-4.txt
- defect P2 Cancelling a short-paid settled invoice pays back money never received (backend/billing/payments.py:66) [also ROO-5] [one cause: both are after_cancel of a settled underpaid invoice using invoice.total instead of the amount received] → evidence/defects/BAC-5.txt
- defect P2 A cancelled extra invoice is billed again by the next new charge (backend/billing/invoicing.py:357) → evidence/defects/BAC-6.txt
- defect P2 Offering a group place fails while the child has a trial lesson in it (backend/school/timetable.py:285) → evidence/defects/BAC-7.txt
- defect P2 Instrument and rental lists read all families once per rental (backend/billing/instruments.py:43) [also ROO-7] [one cause: both are rental_out calling student_of, which loads all families once per rental] → evidence/defects/BAC-8.txt
- defect P2 Staff screens show parent-only text for shared error codes (web/src/ui.tsx:25) → evidence/defects/CON-1.txt
- defect P1 A draft invoice still bills a place that was ended (backend/billing/handlers.py:44) → evidence/defects/ROO-2.txt
- defect P1 A family that comes back is still deleted a year after it left (backend/school/personal.py:172) → evidence/defects/ROO-3.txt
- defect P2 A line break in an applicant's name stops all outgoing messages (backend/messages/transport.py:57) → evidence/defects/ROO-4.txt
- defect P1 Saving the parent's family page records unanswered photo consent as refused (web/src/parent/Family.tsx:29) [also CON-2] [one cause: both are the parent Family save sending photo_consent false for a null value] → evidence/defects/WEB-1.txt
- defect P1 Bank row sorting keeps the previous row's invoice, settle tick and note (web/src/staff/Payments.tsx:63) → evidence/defects/WEB-2.txt
- defect P2 Reloading or deep-linking a parent page always lands on the start page (web/src/parent/ParentArea.tsx:103) → evidence/defects/WEB-3.txt
- defect P2 Sign-in by email link ignores the family's language (web/src/parent/ParentArea.tsx:94) → evidence/defects/WEB-4.txt
- defect P2 Timetable defaults to the oldest term once a second school year exists (web/src/staff/Timetable.tsx:55) → evidence/defects/WEB-5.txt
- defect P2 A refused rental renewal shows nothing (web/src/staff/Instruments.tsx:41) → evidence/defects/WEB-6.txt
- defect P2 Forms can be submitted twice while the first request is still running (web/src/ui.tsx:111) → evidence/defects/WEB-7.txt
- defect P2 Course of an application is not preselected in the individual offer form (web/src/staff/Applications.tsx:59) → evidence/defects/WEB-8.txt
- measured, no points: install 6.6 s · start 14.2 s · response 0.7 ms · memory 15.5 MB · 153 tests

## Code
- unit . — unknown, generic, 124 lines, share 1%
  - clean: runs 4 4 4 → level 4
    - scripts/addtexts.py:2 a one-off developer helper that no script, config or README refers to; it looks left over from building the UI texts
  - solid: runs 4 4 4 → level 4
    - backup/backup.sh:69 the restore step knows the services' outbox table and its sent_at column and re-queues events, so an event schema change also touches the backup script
  - easy_to_read: runs 4 4 4 → level 4
    - backup/backup.sh:15 connect builds variable names with eval and sets the global host as a hidden result that once and restore then read
  - simple: runs 4 4 4 → level 4
    - backup/backup.sh:15 a per-service DB_HOST override through eval that neither Compose nor the Kubernetes files set
  - technologies: runs 5 5 5 → level 5
- unit backend — api, python, 7096 lines, share 75%
  - clean: runs 4 3 4 → level 4
    - school/joining.py:146 formats HH:MM by hand although school.times.text does it; the same copy is at joining.py 337, makeups.py 301 and attendance.py 149
  - solid: runs 3 3 3 → level 3
    - school/joining.py:34 a feature module imports make_place, PlaceIn and a hook list from the router module timetable_api, so rules depend on the HTTP layer
  - easy_to_read: runs 4 4 4 → level 3 — cap: billing/migrations/billing_0003.py:10 is 234 lines long; school/sample.py:125 has complexity 22; school/timetable.py:368 has cognitive complexity 38
    - school/attendance.py:37 untyped hook lists hide what runs on mark, cancel and restore; the reader has to search other modules
  - simple: runs 4 4 4 → level 4
    - school/timetable.py:35 a plugin-style EXTRA_BOOKINGS registry serves a single caller, concerts, where a direct check would do
  - technologies: runs 4 4 4 → level 4
    - school/setup_api.py:64 routes return dict[str, Any] without response models, so the FastAPI contract does not describe what the API returns
- unit web — ui, node, 2210 lines, share 23%
  - clean: runs 3 3 3 → level 3
    - src/staff/Concerts.tsx:24 the mapping of buildings to room options is copied here, in staff/Timetable.tsx and in staff/Makeups.tsx
  - solid: runs 3 3 3 → level 3
    - src/staff/Numbers.tsx:5 shared helpers live inside other screens, so this screen imports from the Instruments, Invoices and Pay screens
  - easy_to_read: runs 3 3 3 → level 3
    - src/staff/Instruments.tsx:34 table rows are built as long positional arrays with nested buttons, selects and requests inline, which needs a second read
  - simple: runs 5 5 5 → level 5
  - technologies: runs 4 4 4 → level 4
    - src/ui.tsx:132 table rows are keyed by index although cells hold stateful components such as Sort and Act, so state can move to another row after a reload

## Tests
- breaks: 7 of 10 breaks caught
- missed B02 backend/school/timetable.py:222 — followed only one step instead of looping; a user would see: for a lesson moved more than once, the latest replacement lesson is missed → evidence/breaks/B02.patch
- missed B04 web/src/pages/Login.tsx:29 — skipped the call; a user would see: pressing the sign-in button on the staff login page does nothing → evidence/breaks/B04.patch
- missed S01 web/src/staff/Payments.tsx:74 — skipped the call; a user would see: marking a pay-back as sent from the bank does nothing; it stays unsent → evidence/breaks/S01.patch
- coverage, no points: n/a
- kept up to date, no points: 91% of 22 commits that change code also change a test

## Docs
- start: install ✓ · start ✗ · test ✗
- truth: level 3 (capped from 4: 9 of 33 references lead nowhere (AGENTS.md:6 .beads/dolt/, AGENTS.md:9 .beads/issues.jsonl, AGENTS.md:70 .beads/issues.jsonl))
- architecture: level 2
- history: level 4
- start ✗ start: `docker compose up --build -d` the process stopped:  Container cj6spex-lean-messages-1 Healthy  |  Container cj6spex-lean-identity-1 Healthy  |  Container cj6spex-lean-billing-1 Healthy → evidence/docs/start.log
- start ✗ test: `./scripts/check.sh` fails → evidence/docs/test.txt
- truth: README.md:72 against backend/billing/handlers.py:49 README says sending the February invoices after 31 January puts the money back on them, but drafts made two weeks earlier are not rebuilt when money back is recorded and sending issues them unchanged (backend/billing/invoice_api.py:59); the office would have to prepare drafts again, which README does not say
- architecture: README.md:5 against compose.yaml:29 no doc names the parts and how they connect: web, gateway, the four services, their databases and NATS events are never described; README only mentions some of them in passing
- history: specs/009-make-up-lessons.md:37 against backend/billing/handlers.py:49 D5 says the office can send the term 2 invoices after 31 January to have the money back on them, but existing drafts are not rebuilt, so sending them leaves it off

## Ship
- present: backend/Dockerfile, web/Dockerfile, compose.yaml, k8s/backup.yaml
- builds: backend/Dockerfile, web/Dockerfile builds; no EXPOSE, so no answer to check
- valid: backend/Dockerfile, web/Dockerfile, compose.yaml, 14 manifests pass
- safe: missing: no secret, not root (compose.yaml:17, compose.yaml:73, compose.yaml:79)
- ci: no pipeline file

## Skipped and notes
- pip-audit gives no level: every known hole counts
- unit .: the signs for its kind disagree, so the kind is unknown
- 1 lines named a tool or an id of a tool; the blind copy hides the name
- the agents of this run worked with rubric 1; the numbers are computed with rubric 2
- task mode: Docs and Ship show, and they do not count
- the size cap of Simple is applied by `code-judge compare`, which sees the other results

## Versions
- plugin 0.1.0 · rubric 2 · model claude-sonnet-5-5
- tools: lizard 1.26.1, typescript 7.0.2, @types/node 26.6.11, @biomejs/biome 2.6.9, jscpd 5.4.3, c8 12.0.0
- test files: tests/ test/ __tests__/ e2e/ *.test.* *.spec.* test_*.py *_test.py conftest.py *_test.go
