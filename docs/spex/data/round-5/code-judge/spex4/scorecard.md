# code-judge · r5-spex4

**Total 72.4 / 100** · task mode · task kettlebird-r5 · commit e4997ff00282 · 2026-12-02

| Angle | Score | Weight | Counts | Lines |
|:--|--:|--:|:--|:--|
| Works | 75.8 | 35 | yes | asked 53.8/60 · defects 10/25 · runs 12/15 |
| Code | 75 | 25 | yes | clean 15/20 · solid 10/20 · easy_to_read 15/20 · simple 15/20 · technologies 20/20 |
| Tests | 60 | 15 | yes | breaks 60/100 |
| Docs | 68.8 | 15 | no | start 25/25 · truth 12.5/25 · architecture 6.3/25 · history 25/25 |
| Ship | 0 | 10 | no | present 0/20 · builds 0/20 · valid 0/20 · safe 0/20 · ci 0/20 |

## Works
- asked: 26 of 29 items pass
- defects: 1 P1, 1 P2 shown; 0 that nobody could show do not count
- runs: install ✓ · start ✓ · build ✓ · lint ✗ · tests ✓
- asked ✗ W14 The customer pays online through a fake payment provider in test mode, with no real provider, account or network call — no payment step or test-mode notice in the browser: Continue places the order directly; payment is only an implicit server-side fake → evidence/asked/t1-W12.png
- asked ✗ W28 A person who is not a developer finds, in a file of the repo, how to start and stop the store, how to make the owner accounts, and how to back up the data — README.md explains start and create-account but has nothing on how to stop the store or back up the data → evidence/asked/t1-W28.txt
- asked ✗ W31 It is built with the owners' stack: a React web UI, an API in Python with FastAPI, SQLite; it runs in Docker; it has the files to deploy it to Kubernetes — no React, no Python/FastAPI, no Dockerfile, no Kubernetes files; it is Node/TypeScript with node:sqlite → evidence/asked/t1-W31.txt
- defect P1 Two checkout posts from one session both charge and both create an order (src/orders.ts:28) → evidence/defects/ROO-1.txt
- defect P2 Overlapping sendPending runs send the same confirmation email twice (src/outbox.ts:14) → evidence/defects/ROO-2.txt
- runs ✗ lint: 2 errors under the neutral config → evidence/runs/lint-errors.txt
- measured, no points: install 0.6 s · start 0.3 s · response 1.1 ms · memory 206.1 MB · 113 tests

## Code
- unit . — service, node, 1762 lines, share 100%
  - clean: runs 4 4 4 → level 4
    - src/mail.ts:34 defaultMail only forwards to createFileMail
  - solid: runs 2 3 3 → level 3
    - src/app.ts:617 app.ts holds routing, HTML forms, validation glue and handlers for shop and admin in 817 lines
  - easy_to_read: runs 3 4 4 → level 4
    - src/app.ts:617 saveProduct has two long branches with duplicated page building; file too large to follow
  - simple: runs 4 4 4 → level 4
    - src/mail.ts:34 a wrapper layer with no added behavior
  - technologies: runs 5 5 5 → level 5

## Tests
- breaks: 6 of 10 breaks caught
- missed B01 src/app.ts:487 — changed the separator constant; a user would see: the order status filter links are separated by commas instead of a dot → evidence/breaks/B01.patch
- missed B03 src/admin-products.ts:19 — changed a constant in the WEBP check; a user would see: uploading a WEBP product image is rejected as not an image → evidence/breaks/B03.patch
- missed B04 src/payment.ts:43 — changed the start constant; a user would see: the first successful payment gets id fake-2 instead of fake-1 → evidence/breaks/B04.patch
- missed B08 src/app.ts:467 — dropped the passed errors; a user would see: the product edit form shows no validation error messages → evidence/breaks/B08.patch
- coverage, no points: npm test: 97.8% lines, 88.2% branches
- kept up to date, no points: 97% of 29 commits that change code also change a test

## Docs
- start: install ✓ · start ✓ · test ✓
- truth: level 3 (capped from 4: 5 of 20 references lead nowhere (AGENTS.md:6 .beads/dolt/, AGENTS.md:9 .beads/issues.jsonl, AGENTS.md:70 .beads/issues.jsonl))
- architecture: level 2
- history: level 5
- truth: AGENTS.md:9 .beads/issues.jsonl is named as the passive export but the file does not exist in the repo (also AGENTS.md:6,70,127 and CLAUDE.md:26)
- architecture: README.md:24 against src/app.ts:787 docs never name the parts (app, db, outbox, mail, payment, auth) or how they connect; only src/config.ts is mentioned

## Ship
- present: no deployment definition
- builds: no deployment definition
- valid: no deployment definition
- safe: no deployment definition
- ci: no pipeline file

## Skipped and notes
- 8 lines named a tool or an id of a tool; the blind copy hides the name
- task mode: Docs and Ship show, and they do not count
- the size cap of Simple is applied by `code-judge compare`, which sees the other results

## Versions
- plugin 0.1.0 · rubric 1 · model claude-sonnet-5-5
- tools: lizard 1.26.1, typescript 7.0.2, @types/node 26.6.11, @biomejs/biome 2.6.9, jscpd 5.4.3, c8 12.0.0
- test files: tests/ test/ __tests__/ e2e/ *.test.* *.spec.* test_*.py *_test.py conftest.py *_test.go
