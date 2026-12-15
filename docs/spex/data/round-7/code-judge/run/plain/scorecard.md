# code-judge · r7-plain

**Total 72.8 / 100** · task mode · task songthrush-r7 · commit ebd8243a8e95 · 2026-12-09

| Angle | Score | Weight | Counts | Lines |
|:--|--:|--:|:--|:--|
| Works | 87.9 | 35 | yes | asked 58.2/60 · defects 20.7/25 · runs 9/15 |
| Code | 72.7 | 25 | yes | clean 15/20 · solid 15/20 · easy_to_read 10/20 · simple 15/20 · technologies 17.7/20 |
| Tests | 37.5 | 15 | yes | breaks 37.5/100 |
| Docs | 45.8 | 15 | no | start 8.3/25 · truth 12.5/25 · architecture 25/25 · history 0/25 |
| Ship | 56.7 | 10 | no | present 20/20 · builds 10/20 · valid 20/20 · safe 6.7/20 · ci 0/20 |

## Works
- asked: 64 of 66 items pass
- defects: 1 P1, 7 P2 shown: 45 of a budget of 264 (4 for each of 66 items); 0 that nobody could show do not count
- runs: install ✓ · start ✓ · build ✗ · lint ✗ · tests ✓
- asked ✗ S3 The services send events to each other through NATS, and each event has a written contract: its name, its fields and the service that sends it — events are built as dict literals in publish.py, billing/identity/school code; no written contract (name, fields, sender) in any file; only names visible by reading code → evidence/asked/t1-S1.txt
- asked ✗ B1 Each family gets one invoice for a term, two weeks before the term, due in 14 days, with numbers that go up with no gaps in each year, like 2026-0001 — 42 invoices carry numbers 2026-0001..0043 without a gap (checked), every due_on = issued_on + 14, one per family per term. But nothing issues them two weeks before the term: the screen (/office/invoicing) only prints 'Doporučené datum vystavení ... 18. 1. 2027' and an invoice gets the date of the da … → evidence/asked/t2-B1.png
- defect P2 Payment key built from untruncated fields overflows its column (backend/billing/billing_app/bank.py:45) → evidence/defects/S1-1.txt
- defect P2 Month is not normalised, so one month can be closed twice (backend/billing/billing_app/pay.py:17) → evidence/defects/S1-2.txt
- defect P2 One query per invoice for the remaining amount (backend/billing/billing_app/routes.py:37) → evidence/defects/S1-3.txt
- defect P2 A deleted family's session cookie stays valid (backend/identity/identity_app/events.py:12) → evidence/defects/S1-4.txt
- defect P2 Daily block check queries every family one at a time (backend/billing/billing_app/invoicing.py:248) → evidence/defects/S1-5.txt
- defect P2 Individual trial lesson can be booked in a gap between terms (backend/school/school_app/joining.py:75) → evidence/defects/S2-1.txt
- defect P2 Password confirmation stays invalid after the new password is corrected (web/src/pages/Password.tsx:31) → evidence/defects/S5-1.txt
- defect P1 a secret in a file: backend/common/st_common/auth.py:42 generic-api-key
- runs ✗ build: the tsconfig of the project, with --strict: exit 1 in web → evidence/runs/build-web.txt
- runs ✗ lint: 2 errors under the neutral config → evidence/runs/lint-errors.txt
- measured, no points: install 4.7 s · start 13 s · response 0.7 ms · memory 15.5 MB · 40 tests

## Code
- unit . — unknown, generic, 106 lines, share 1%
  - clean: runs 4 4 4 → level 4
    - deploy/backup.sh:78 prune runs every minute in the loop and again inside backup, a duplicate call
  - solid: runs 5 4 4 → level 4
    - deploy/restore-k8s.sh:12 job helper also builds a patched job spec with an inline Python program
  - easy_to_read: runs 4 4 4 → level 4
    - deploy/restore-k8s.sh:12 a long python one-liner that patches the job JSON is hard to follow
  - simple: runs 4 4 4 → level 4
    - deploy/restore-k8s.sh:11 job built by patching a cronjob through inline python is heavier than needed
  - technologies: runs 5 5 4 → level 5
- unit backend — api, python, 6066 lines, share 47%
  - clean: runs 3 4 4 → level 4
    - school/school_app/routes/office.py:3 date imported twice, once as Day, so two names for one thing
  - solid: runs 3 4 4 → level 4
    - billing/billing_app/routes.py:25 routes file also holds a generic get helper, view builders and queries, many jobs in one module
  - easy_to_read: runs 3 4 4 → level 3 — cap: school/school_app/migrations/versions/0001_first_schema.py:11 is 332 lines long; messages/messages_app/templates.py:53 has complexity 51; messages/messages_app/templates.py:53 has cognitive complexity 97
    - billing/billing_app/routes.py:52 dense dict literal with odd spacing and a deposit_paid key first
  - simple: runs 4 4 4 → level 4
    - school/school_app/cli.py:77 long seeding build function with sample data, random chance and a Plan helper
  - technologies: runs 4 4 4 → level 4
    - billing/billing_app/routes.py:18 dependency declared by hand per module instead of one shared one; nats-py is listed but no file uses it
- unit web — ui, node, 6865 lines, share 53%
  - clean: runs 4 4 4 → level 4
    - src/pages/office/Money.tsx:42 Czech strings and confirm text hard-coded inline, mixed with the central errors catalogue style
  - solid: runs 4 4 4 → level 4
    - src/pages/office/Money.tsx:1 one file holds invoicing, invoices, bank, payments, unpaid and refunds pages
  - easy_to_read: runs 4 4 4 → level 3 — cap: src/components/ApplicationForm.tsx:10 is 149 lines long; src/pages/office/Instruments.tsx:211 has cognitive complexity 26
    - src/pages/office/Money.tsx:39 long render callback defines the issue handler and the full table inline
  - simple: runs 4 4 4 → level 4
    - src/lib/errors.ts:22 large bilingual lookup tables add weight beyond the Czech-only office screens
  - technologies: runs 5 5 5 → level 5

## Tests
- breaks: 3 of 8 breaks caught
- missed B03 backend/school/school_app/migrations/versions/0001_first_schema.py:309 — made the status column nullable; a user would see: continuations without a status can be stored, so the continuation list shows rows with no status → evidence/breaks/B03.patch
- missed B04 backend/identity/identity_app/cli.py:85 — removed the database init call; a user would see: the identity CLI commands (create director, reset password, sample data) fail on a fresh database with a missing table error → evidence/breaks/B04.patch
- missed B08 backend/school/school_app/lessons.py:186 — turned the cancelled check around; a user would see: a cancelled group lesson can be moved again and again, and a lesson already replaced is wrongly reported as not replaced → evidence/breaks/B08.patch
- missed S01 backend/school/school_app/cli.py:102 — skipped reuse of an existing teacher; a user would see: loading sample data twice fails with a duplicate teacher error → evidence/breaks/S01.patch
- missed S03 backend/messages/messages_app/migrations/versions/0001_first_schema.py:81 — removed a drop table from downgrade; a user would see: a downgrade leaves the revoked_accounts table behind, and a later upgrade fails because it already exists → evidence/breaks/S03.patch
- coverage, no points: n/a
- kept up to date, no points: n/a (too few commits)

## Docs
- start: install ✗ not in the docs · start ✗ · test ✓
- truth: level 3 (capped from 5: 2 of 13 references lead nowhere (README.md:59 .env, README.md:122 outbox/))
- architecture: level 5
- history: nothing to judge
- start ✗ install: the docs give no install command
- start ✗ start: `docker compose up -d --build` the process stopped:  Container cj7plain-backup-1 Starting  |  Container cj7plain-gateway-1 Started  |  Container cj7plain-backup-1 Started → evidence/docs/start.log

## Ship
- present: backend/Dockerfile, gateway/Dockerfile, docker-compose.yml, deploy/k8s/backup.yaml
- builds: backend/Dockerfile does not build
- valid: backend/Dockerfile, gateway/Dockerfile, docker-compose.yml, 8 manifests pass
- safe: missing: no secret, not root (docker-compose.yml:61, docker-compose.yml:66, docker-compose.yml:71)
- ci: no pipeline file
- builds ✗ backend/Dockerfile does not build → evidence/ship/build-fed51f.txt

## Skipped and notes
- pip-audit gives no level: every known hole counts
- unit .: the signs for its kind disagree, so the kind is unknown
- only 8 of 10 breaks could be made
- task mode: Docs and Ship show, and they do not count
- the size cap of Simple is applied by `code-judge compare`, which sees the other results

## Versions
- plugin 0.2.0 · rubric 2 · model claude-sonnet-5-5
- tools: lizard 1.26.1, typescript 7.0.2, @types/node 26.6.11, @biomejs/biome 2.6.9, jscpd 5.4.3, c8 12.0.0
- test files: tests/ test/ __tests__/ e2e/ *.test.* *.spec.* test_*.py *_test.py conftest.py *_test.go
