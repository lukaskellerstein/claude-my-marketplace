# code-judge · r7-spex-lean

**Total 81.6 / 100** · task mode · task songthrush-r7 · commit a5cb99f7fef5 · 2026-12-09

| Angle | Score | Weight | Counts | Lines |
|:--|--:|--:|:--|:--|
| Works | 91.5 | 35 | yes | asked 59.1/60 · defects 17.4/25 · runs 15/15 |
| Code | 68.7 | 25 | yes | clean 15/20 · solid 11.3/20 · easy_to_read 11.2/20 · simple 15/20 · technologies 16.2/20 |
| Tests | 80 | 15 | yes | breaks 80/100 |
| Docs | 45.8 | 15 | no | start 8.3/25 · truth 12.5/25 · architecture 6.3/25 · history 18.8/25 |
| Ship | 66.7 | 10 | no | present 20/20 · builds 20/20 · valid 20/20 · safe 6.7/20 · ci 0/20 |

## Works
- asked: 65 of 66 items pass
- defects: 1 P1, 14 P2 shown: 80 of a budget of 264 (4 for each of 66 items); 1 that nobody could show do not count
- runs: install ✓ · start ✓ · build ✓ · lint ✓ · tests ✓
- asked ✗ S3 The services send events to each other through NATS, and each event has a written contract: its name, its fields and the service that sends it — events travel over NATS JetStream (common/events.py) but there is no written contract per event (name, fields, sender): descriptions are scattered decision lines in specs/*.md, and parent.invite (school to identity) is not written down anywhere → evidence/asked/t1-S3.txt
- defect P1 Card payment is always the fake provider, so anyone can mark an invoice paid (backend/billing/cards.py:33) → evidence/defects/S1-1.txt
- defect P2 A missing price in new_charge fails the event forever and blocks all billing events (backend/billing/invoicing.py:416) → evidence/defects/S1-2.txt
- defect P2 Half-built extra draft is committed when a price is missing (backend/billing/invoicing.py:429) → evidence/defects/S1-3.txt
- defect P2 Every matched bank row rescans all invoices and all families (backend/billing/payments.py:52) → evidence/defects/S1-4.txt
- defect P2 Rental list loads every family for each rental (backend/billing/instruments.py:42) → evidence/defects/S1-5.txt
- defect P2 Cancelling an invoice settled for less refunds the full total (backend/billing/payments.py:77) → evidence/defects/S1-6.txt
- defect P2 Teacher illness cancel aborts entirely when one lesson is in a closed month (backend/school/attendance.py:234) → evidence/defects/S2-1.txt
- defect P2 Public apply adds a child to any existing family by email without proof (backend/school/joining.py:85) → evidence/defects/S2-2.txt
- defect P2 A family that left and came back is deleted with its active places (backend/school/personal.py:177) → evidence/defects/S3-1.txt
- defect P2 Teacher's student list scans all rows once for each student (backend/school/personal.py:65) → evidence/defects/S3-2.txt
- defect P2 An expired summer hold that is paid late gives a double paid booking for one child (backend/school/summer.py:313) → evidence/defects/S3-3.txt
- defect P2 Lesson lists run several queries for each lesson (backend/school/views.py:29) → evidence/defects/S4-1.txt
- defect P2 Reloading a parent page sends the parent back to the start page (web/src/parent/ParentArea.tsx:90) → evidence/defects/S4-2.txt
- defect P2 Today is taken from UTC, so it is yesterday after midnight in Prague (web/src/staff/Timetable.tsx:130) → evidence/defects/S4-3.txt
- defect P2 A director cannot save a rate for only one lesson type (web/src/staff/Pay.tsx:46) → evidence/defects/S4-4.txt
- measured, no points: install 6.7 s · start 18.5 s · response 0.9 ms · memory 10.4 MB · 191 tests

## Code
- unit . — unknown, generic, 124 lines, share 1%
  - clean: runs 4 4 4 → level 4
    - backup/backup.sh:22 date handling carries a GNU/BSD fallback hack with a stray trailing-underscore variable name
  - solid: runs 5 5 5 → level 5
  - easy_to_read: runs 4 4 4 → level 4
    - backup/backup.sh:15 eval-based indirect variable lookup needs a second read
  - simple: runs 4 5 4 → level 4
    - backup/backup.sh:63 dump is converted to a temp sql file then concatenated, extra steps
  - technologies: runs 5 5 5 → level 5
- unit backend — api, python, 7800 lines, share 76%
  - clean: runs 4 4 3 → level 4
    - billing/invoicing.py:36 ON_CANCEL is an untyped list filled in from elsewhere
  - solid: runs 3 3 3 → level 3
    - school/timetable.py:29 module-level hook lists (EXTRA_BOOKINGS, HELD_ROOMS) are mutated by other modules, so dependencies run both ways
  - easy_to_read: runs 4 4 3 → level 3 — cap: billing/migrations/billing_0003.py:10 is 234 lines long; school/timetable.py:106 has complexity 24; school/timetable.py:376 has cognitive complexity 38
    - school/timetable.py:106 check_clashes is long with many branches and needs a second read
  - simple: runs 4 4 4 → level 4
    - school/timetable.py:29 plugin hook lists for later specs add indirection for one caller each
  - technologies: runs 4 4 3 → level 4
    - billing/invoicing.py:8 imports the sqlite dialect, which is not in the defined stack
- unit web — ui, node, 2399 lines, share 23%
  - clean: runs 4 4 4 → level 4
    - src/staff/pages.tsx:33 staff labels are hardcoded Czech here while App.tsx uses staff.* translation keys: two styles
  - solid: runs 4 4 4 → level 4
    - src/staff/Timetable.tsx:48 Timetable does week view, placing, groups, slots and term places in one component; also exports shared helpers
  - easy_to_read: runs 4 4 4 → level 4
    - src/staff/Timetable.tsx:114 dense inline field remapping and map/filter inside JSX needs a second read
  - simple: runs 4 4 4 → level 4
    - src/staff/Timetable.tsx:48 long component mixing several forms and tables
  - technologies: runs 5 5 5 → level 5

## Tests
- breaks: 8 of 10 breaks caught
- missed B01 backend/school/reenrolment.py:65 — moved the limit by one; a user would see: a re-enrolment round is wrongly accepted for a term that starts before the old one ends (or the check is skewed) → evidence/breaks/B01.patch
- missed S02 web/src/parent/Joining.tsx:90 — hid each item; a user would see: the parent's applications list is empty on screen → evidence/breaks/S02.patch
- coverage, no points: n/a
- kept up to date, no points: 92% of 26 commits that change code also change a test

## Docs
- start: install ✓ · start ✗ · test ✗
- truth: level 3 (capped from 4: 11 of 35 references lead nowhere (AGENTS.md:6 .beads/dolt/, AGENTS.md:9 .beads/issues.jsonl, AGENTS.md:70 .beads/issues.jsonl))
- architecture: level 2
- history: level 4
- start ✗ start: `docker compose up --build -d` the process stopped:  Container cj7spex-lean-messages-1 Healthy  |  Container cj7spex-lean-school-1 Healthy  |  Container cj7spex-lean-billing-1 Healthy → evidence/docs/start.log
- start ✗ test: `./scripts/check.sh` fails → evidence/docs/test.txt
- truth: AGENTS.md:6 names .beads/dolt/ which is not in the repo
- architecture: README.md:1 against compose.yaml:30 no doc names the services (gateway, identity, school, billing, messages, nats) and how they connect
- history: CLAUDE.md:75 specs/CHANGES.md named but absent, though no build is open

## Ship
- present: backend/Dockerfile, web/Dockerfile, compose.yaml, k8s/backup.yaml
- builds: backend/Dockerfile, web/Dockerfile builds; no EXPOSE, so no answer to check
- valid: backend/Dockerfile, web/Dockerfile, compose.yaml, 14 manifests pass
- safe: missing: no secret, not root (compose.yaml:17, compose.yaml:73, compose.yaml:79)
- ci: no pipeline file

## Skipped and notes
- pip-audit gives no level: every known hole counts
- unit .: the signs for its kind disagree, so the kind is unknown
- 8 lines named a tool or an id of a tool; the blind copy hides the name
- task mode: Docs and Ship show, and they do not count
- the size cap of Simple is applied by `code-judge compare`, which sees the other results

## Versions
- plugin 0.2.0 · rubric 2 · model claude-sonnet-5-5
- tools: lizard 1.26.1, typescript 7.0.2, @types/node 26.6.11, @biomejs/biome 2.6.9, jscpd 5.4.3, c8 12.0.0
- test files: tests/ test/ __tests__/ e2e/ *.test.* *.spec.* test_*.py *_test.py conftest.py *_test.go
