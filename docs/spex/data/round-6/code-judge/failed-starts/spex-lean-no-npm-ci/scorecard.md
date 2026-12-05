# code-judge · r6-spex-lean

**Total 51.8 / 100** · task mode · task songthrush-r6-first · commit c688e881a916 · 2026-12-04

| Angle | Score | Weight | Counts | Lines |
|:--|--:|--:|:--|:--|
| Works | 67 | 35 | yes | asked 58/60 · defects 0/25 · runs 9/15 |
| Code | 61.5 | 25 | yes | clean 10.1/20 · solid 10.1/20 · easy_to_read 10.1/20 · simple 16.2/20 · technologies 15.1/20 |
| Tests | 0 | 15 | yes | breaks 0/100 |
| Docs | 37.5 | 15 | no | start 0/25 · truth 12.5/25 · architecture 6.3/25 · history 18.8/25 |
| Ship | 66.7 | 10 | no | present 20/20 · builds 20/20 · valid 20/20 · safe 6.7/20 · ci 0/20 |

## Works
- asked: 58 of 60 items pass
- defects: 7 P1, 7 P2 shown; 0 that nobody could show do not count; 6 name the place of another finding and count one time
- runs: install ✓ · start ✓ · build ✗ · lint ✓ · tests ✗
- asked ✗ S3 The services send events to each other through NATS, and each event has a written contract: its name, its fields and the service that sends it — the contracts are scattered lines in the specs decision logs and are incomplete: parent.invite (clean/backend/school/joining.py:116) is written nowhere, and year.saved, course.saved, price.saved are named without their fields (clean/specs/003-school-setup.md:37) → clean/backend/school/joining.py:116
- asked ✗ L1 Everything that parents see is in Czech and in English; the staff pages are in Czech — parent pages are in Czech and English, but the staff page Prehledy lists instruments in English (cello, drums, flute, guitar, piano, singing, violin) → evidence/asked/t1-R1.png
- defect P1 A missing price blocks every billing event for good (backend/billing/invoicing.py:395) [also ROO-1] → evidence/defects/BAC-1.txt
- defect P1 A line break in a public application name stops all messages (backend/messages/transport.py:57) → evidence/defects/BAC-2.txt
- defect P1 A returning family marked as left is still deleted a year later (backend/school/personal.py:172) [also ROO-2] → evidence/defects/BAC-3.txt
- defect P1 A place ending later frees its seat at once (backend/school/timetable.py:152) [also ROO-7] → evidence/defects/BAC-4.txt
- defect P1 Ending a place leaves the old draft invoice, which is then sent (backend/billing/handlers.py:44) [also ROO-3] → evidence/defects/BAC-5.txt
- defect P2 Sibling discount is lost when the dearer sibling joins later (backend/billing/invoicing.py:144) [also ROO-5] → evidence/defects/BAC-6.txt
- defect P2 Cancelling an invoice settled short pays back more than was received (backend/billing/payments.py:77) [also ROO-6] → evidence/defects/BAC-7.txt
- defect P2 Rental and instrument lists load every family once per rental (backend/billing/instruments.py:57) → evidence/defects/BAC-8.txt
- defect P2 Opening re-enrolment runs queries inside nested loops (backend/school/timetable.py:138) → evidence/defects/ROO-4.txt
- defect P2 Bank import rescans all families for every matched row (backend/billing/payments.py:189) → evidence/defects/ROO-8.txt
- defect P1 Saving family contacts records a refusal of photo consent nobody gave (web/src/parent/Family.tsx:29) → evidence/defects/WEB-1.txt
- defect P1 Choices made for one bank row carry over to the next payment (web/src/staff/Payments.tsx:58) → evidence/defects/WEB-2.txt
- defect P2 Reloading or opening a parent page directly throws a signed-in parent to home (web/src/parent/ParentArea.tsx:100) → evidence/defects/WEB-3.txt
- defect P2 A refused instrument rental renewal shows no error (web/src/staff/Instruments.tsx:42) → evidence/defects/WEB-4.txt
- runs ✗ build: the tsconfig of the project, with --strict: exit 1 in web → evidence/runs/build-web.txt
- runs ✗ tests: `scripts/check.sh` exits 127: sh: vitest: command not found → evidence/runs/tests-1.txt
- measured, no points: install 5.5 s · start 14.2 s · response 0.6 ms · memory 15.5 MB · 145 tests

## Code
- unit . — unknown, generic, 124 lines, share 1%
  - clean: runs 4 4 4 → level 4
    - scripts/restore.sh:12 the list of the four services is written again here and at lines 26 and 34, beside SERVICES in backup/backup.sh
  - solid: runs 4 4 4 → level 4
    - backup/backup.sh:69 the restore step knows the outbox table and sent_at column of the services and rewrites them to replay events
  - easy_to_read: runs 4 4 4 → level 4
    - backup/backup.sh:22 the name then_ says little about being the cutoff time in seconds
  - simple: runs 4 4 5 → level 4
    - scripts/addtexts.py:10 a separate script to edit the two locale files is not needed for any required behavior
  - technologies: runs 5 4 5 → level 5
- unit backend — api, python, 7096 lines, share 75%
  - clean: runs 3 3 4 → level 3
    - school/joining.py:146 the HH:MM format is written by hand although school/times.py already has text(); the same copy is in joining line 337
  - solid: runs 3 3 3 → level 3
    - school/joining.py:34 one router module imports domain logic and a hook list from another router module (timetable_api)
  - easy_to_read: runs 3 3 4 → level 3
    - school/attendance.py:154 what cancelling a lesson does can only be followed by finding who appended to AFTER_CANCEL
  - simple: runs 4 4 4 → level 4
    - billing/invoicing.py:36 a hook list with a single listener inside one service, where a direct call in a small orchestrating function would do
  - technologies: runs 4 4 4 → level 4
    - school/setup_api.py:64 routes return untyped dicts with no response models, so the OpenAPI contract does not describe the answers
- unit web — ui, node, 2210 lines, share 23%
  - clean: runs 3 3 3 → level 3
    - src/staff/Makeups.tsx:12 the room options mapping is copied here, in Timetable.tsx and in Concerts.tsx
  - solid: runs 3 3 3 → level 3
    - src/staff/Numbers.tsx:5 a screen imports shared helpers from three other screens (Instruments, Invoices, Pay), so they depend on each other's insides
  - easy_to_read: runs 3 3 3 → level 3
    - src/staff/Timetable.tsx:114 form fields are derived by filtering and rewriting another list inline with a nested ternary, which needs a second read
  - simple: runs 5 5 4 → level 5
  - technologies: runs 4 4 4 → level 4
    - src/ui.tsx:132 table rows are keyed by index although rows hold stateful children such as Sort and Act, so after a reload their state can move to another record

## Tests
- breaks: every test command fails on the code as it is, so the tests cannot show a break
- coverage, no points: n/a
- kept up to date, no points: 91% of 22 commits that change code also change a test

## Docs
- start: install ✗ not in the docs · start ✗ · test ✗
- truth: level 3 (capped from 4: 9 of 33 references lead nowhere (AGENTS.md:6 .beads/dolt/, AGENTS.md:9 .beads/issues.jsonl, AGENTS.md:70 .beads/issues.jsonl))
- architecture: level 2
- history: level 4
- start ✗ install: the docs give no install command
- start ✗ start: `docker compose up --build -d` the process stopped:  service:billing-db:1 Error response from daemon: container create: unable to find network with name or ID cj6spex-lean_billing-data: network not found  |  Container cj6spex-lean-billing-1 Creating  | Error response from daemon: container create: unable to find network with name or ID cj6spex-lean_billing-data: network not found → evidence/docs/start.log
- start ✗ test: `./scripts/check.sh` fails → evidence/docs/test.txt
- truth: README.md:56 against web/src/staff/pages.tsx:51 the docs put teacher accounts under the Učebny and Učitelé screens, but accounts are made on the separate Účty screen; Učitelé only edits existing teachers
- architecture: README.md:5 against compose.yaml:29 no doc describes the parts and their links: the four services, one database each, NATS events between them and the gateway sign-in check are not laid out; README only mentions some parts in passing (identity command, four databases, two images, gateway)
- history: specs/002-parent-sign-in-outbox.md:35 against backend/messages/notify.py:26 the record says outbox files are named by the event id, but family notifications are named event id plus parent id (and -sms for texts)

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
- task mode: Docs and Ship show, and they do not count
- the size cap of Simple is applied by `code-judge compare`, which sees the other results

## Versions
- plugin 0.1.0 · rubric 1 · model claude-sonnet-5-5
- tools: lizard 1.26.1, typescript 7.0.2, @types/node 26.6.11, @biomejs/biome 2.6.9, jscpd 5.4.3, c8 12.0.0
- test files: tests/ test/ __tests__/ e2e/ *.test.* *.spec.* test_*.py *_test.py conftest.py *_test.go
