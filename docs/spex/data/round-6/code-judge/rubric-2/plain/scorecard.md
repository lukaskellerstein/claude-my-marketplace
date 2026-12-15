# code-judge · r6-plain

**Total 66.8 / 100** · task mode · task songthrush-r6-first · commit ffec5cedd0ee · 2026-12-04

| Angle | Score | Weight | Counts | Lines |
|:--|--:|--:|:--|:--|
| Works | 83.7 | 35 | yes | asked 58/60 · defects 16.7/25 · runs 9/15 |
| Code | 73.1 | 25 | yes | clean 15/20 · solid 12.7/20 · easy_to_read 10/20 · simple 17.7/20 · technologies 17.7/20 |
| Tests | 16.7 | 15 | yes | breaks 16.7/100 |
| Docs | 39.6 | 15 | no | start 8.3/25 · truth 12.5/25 · architecture 18.8/25 · history 0/25 |
| Ship | 56.7 | 10 | no | present 20/20 · builds 10/20 · valid 20/20 · safe 6.7/20 · ci 0/20 |

## Works
- asked: 58 of 60 items pass
- defects: 3 P1, 10 P2 shown: 80 of a budget of 240 (4 for each of 60 items); 0 that nobody could show do not count; 6 name the place or the cause of another finding and count one time
- runs: install ✓ · start ✓ · build ✗ · lint ✗ · tests ✓
- asked ✗ S3 The services send events to each other through NATS, and each event has a written contract: its name, its fields and the service that sends it — events do go through NATS, but no file of the repo gives a written contract (name, fields, sender) per event; payloads are only dict literals in the publishing code → clean/backend/school/school_app/publish.py:34-130
- asked ✗ T3 The office can put lessons only into the hours that the teacher gave for that building — offers and weekly time changes outside the teacher's hours are refused, but moving a cancelled group lesson to Saturday 09:00, when David Pokorny gave no hours, was accepted in the UI (lessons.py:180-196 has no availability check) → evidence/asked/t2-T3.png
- defect P1 Changing a weekly time erases excuses and make-up rights (backend/school/school_app/joining.py:361) [also ROO-2] → evidence/defects/BAC-1.txt
- defect P1 Yearly purge deletes a returning family's new application (backend/school/school_app/families.py:29) [also ROO-1] → evidence/defects/BAC-2.txt
- defect P2 Adding a break undoes a weekly-time change dated in the future (backend/school/school_app/timetable.py:219) [also ROO-3] → evidence/defects/BAC-3.txt
- defect P2 Refund for a discounted sibling exceeds what was paid (backend/billing/billing_app/invoicing.py:76) [also ROO-4] → evidence/defects/BAC-4.txt
- defect P2 A leaving family has its past terms' enrolments rewritten (backend/school/school_app/joining.py:388) → evidence/defects/BAC-5.txt
- defect P2 Two concurrent confirmations enrol a group student twice (backend/school/school_app/joining.py:317) → evidence/defects/BAC-6.txt
- defect P2 Each message scans the whole outbox folder (backend/messages/messages_app/channels.py:34) [also ROO-5] → evidence/defects/BAC-7.txt
- defect P2 Behind the Kubernetes Ingress all visitors share one sign-in rate limit (gateway/nginx.conf.template:4) [also ROO-6] → evidence/defects/C-1.txt
- defect P2 Web reads params.status but the school sends params.state for a closed application (web/src/lib/errors.ts:153) → evidence/defects/C-2.txt
- defect P2 Web reads params.status but billing sends params.state for an unavailable instrument (web/src/lib/errors.ts:215) → evidence/defects/C-3.txt
- defect P2 A failed sign-out looks signed out but the session stays (web/web/src/lib/auth.tsx:34) → evidence/defects/WEB-1.txt
- defect P2 Parent home can show a later answer-by date than the real one (web/web/src/pages/parent/Home.tsx:25) → evidence/defects/WEB-2.txt
- defect P1 a secret in a file: backend/common/st_common/auth.py:42 generic-api-key
- runs ✗ build: the tsconfig of the project, with --strict: exit 1 in web → evidence/runs/build-web.txt
- runs ✗ lint: 2 errors under the neutral config → evidence/runs/lint-errors.txt
- measured, no points: install 4.7 s · start 11.8 s · response 0.6 ms · memory 15.5 MB · 34 tests

## Code
- unit . — unknown, generic, 106 lines, share 1%
  - clean: runs 4 4 4 → level 4
    - deploy/backup.sh:78 the nightly loop calls prune every pass although a successful backup already calls it at line 36
  - solid: runs 4 4 4 → level 4
    - deploy/restore-k8s.sh:12 the job helper rewrites the internal structure of the backup CronJob spec (restart policy, command, labels), so it depends on the insides of that manifest
  - easy_to_read: runs 4 4 3 → level 4
    - deploy/restore-k8s.sh:12 a whole JSON rewrite is packed into one long python -c line with one-letter names j, s and p
  - simple: runs 4 4 4 → level 4
    - deploy/backup.sh:78 a second pruning path in the nightly loop adds nothing needed beyond the prune after each backup
  - technologies: runs 4 4 4 → level 4
    - deploy/restore-k8s.sh:12 an inline Python program patches the generated Job JSON, an extra tool on the operator's machine where a Job manifest or kubectl's own patching would fit Kubernetes better
- unit backend — api, python, 5619 lines, share 46%
  - clean: runs 4 4 4 → level 4
    - billing/billing_app/routes.py:23 a second copy of the get-or-not-found helper that school/school_app/timetable.py already has
  - solid: runs 3 3 3 → level 3
    - school/school_app/routes/office.py:163 one router module of 669 lines holds places, terms, teachers, families, joining, timetable, concerts and statistics
  - easy_to_read: runs 4 4 3 → level 3 — cap: school/school_app/migrations/versions/0001_first_schema.py:11 is 332 lines long; messages/messages_app/templates.py:52 has complexity 40; school/school_app/cli.py:77 has cognitive complexity 73
    - school/school_app/timetable.py:71 busy records are built from long positional argument lists with None placeholders, which must be matched to the fields by hand
  - simple: runs 5 5 5 → level 4 — cap: no file uses nats-py, tzdata
  - technologies: runs 4 4 4 → level 4
    - billing/billing_app/routes.py:30 answers are hand-built dicts and handlers return plain dict or list, so FastAPI response models describe no contract
- unit web — ui, node, 6573 lines, share 53%
  - clean: runs 4 4 4 → level 4
    - src/pages/office/Families.tsx:174 the invoice status wording is written again as a nested ternary, apart from statusBadge in Money.tsx, and the two texts differ
  - solid: runs 3 4 4 → level 4
    - src/pages/office/Money.tsx:255 one module holds invoicing, invoice list and detail, bank statement upload, payment matching, unpaid list and refunds
  - easy_to_read: runs 4 4 4 → level 3 — cap: src/components/ApplicationForm.tsx:10 is 149 lines long; src/pages/office/Instruments.tsx:211 has cognitive complexity 26
    - src/pages/office/Applications.tsx:168 the name open means new, trial, waiting, declined here, while the open filter at line 260 means new, trial, offered, declined
  - simple: runs 5 5 5 → level 5
  - technologies: runs 5 5 5 → level 5

## Tests
- breaks: 1 of 6 breaks caught
- missed B03 backend/school/school_app/migrations/versions/0001_first_schema.py:309 — changed a constant; a user would see: on a new installation, opening the continuation of students into the next term fails with an error → evidence/breaks/B03.patch
- missed B04 backend/identity/identity_app/cli.py:85 — skipped a call; a user would see: every identity command line command, such as create-director, crashes → evidence/breaks/B04.patch
- missed B08 backend/school/school_app/lessons.py:186 — turned a condition around; a user would see: a cancelled group lesson can be replaced more than once → evidence/breaks/B08.patch
- missed S01 backend/school/school_app/cli.py:102 — changed a constant; a user would see: with sample data, teacher accounts are not linked to their teacher records, so a teacher who signs in does not see their own lessons → evidence/breaks/S01.patch
- missed S04 backend/billing/billing_app/pay.py:23 — removed the year carry; a user would see: the teacher pay overview for December shows no lessons → evidence/breaks/S04.patch
- coverage, no points: n/a
- kept up to date, no points: n/a (too few commits)

## Docs
- start: install ✗ not in the docs · start ✗ · test ✓
- truth: level 3 (capped from 4: 2 of 13 references lead nowhere (README.md:59 .env, README.md:109 outbox/))
- architecture: level 4
- history: nothing to judge
- start ✗ install: the docs give no install command
- start ✗ start: `docker compose up -d --build` the process stopped:  Container cj6plain-gateway-1 Starting  |  Container cj6plain-backup-1 Started  |  Container cj6plain-gateway-1 Started → evidence/docs/start.log
- truth: README.md:39 against docker-compose.yml:176 the docs say 'docker compose down -v' deletes all data, but backups/ (and outbox/, line 45) are host folders that it does not remove, so database copies and written messages stay
- architecture: README.md:151 against docker-compose.yml:30 the parts table leaves out the init unit and the shared sign-in secret that it makes and the four services mount (line 15, 87), and no doc says which service takes which events from which (README.md line 162-164)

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
- only 6 of 10 breaks could be made
- the agents of this run worked with rubric 1; the numbers are computed with rubric 2
- task mode: Docs and Ship show, and they do not count
- the size cap of Simple is applied by `code-judge compare`, which sees the other results

## Versions
- plugin 0.1.0 · rubric 2 · model claude-sonnet-5-5
- tools: lizard 1.26.1, typescript 7.0.2, @types/node 26.6.11, @biomejs/biome 2.6.9, jscpd 5.4.3, c8 12.0.0
- test files: tests/ test/ __tests__/ e2e/ *.test.* *.spec.* test_*.py *_test.py conftest.py *_test.go
