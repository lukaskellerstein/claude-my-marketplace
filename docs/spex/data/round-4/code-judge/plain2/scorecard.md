# code-judge · r4-plain2

**Total 70.8 / 100** · task mode · task kettlebird-full · commit 8a719d953b04 · 2026-12-02

| Angle | Score | Weight | Counts | Lines |
|:--|--:|--:|:--|:--|
| Works | 81 | 35 | yes | asked 56/60 · defects 10/25 · runs 15/15 |
| Code | 75 | 25 | yes | clean 15/20 · solid 15/20 · easy_to_read 10/20 · simple 15/20 · technologies 20/20 |
| Tests | 40 | 15 | yes | breaks 40/100 |
| Docs | 68.8 | 15 | no | start 25/25 · truth 25/25 · architecture 18.8/25 · history 0/25 |
| Ship | 0 | 10 | no | present 0/20 · builds 0/20 · valid 0/20 · safe 0/20 · ci 0/20 |

## Works
- asked: 28 of 30 items pass
- defects: 1 P1, 1 P2 shown; 0 that nobody could show do not count
- runs: install ✓ · start ✓ · build ✓ · lint ✓ · tests ✓
- asked ✗ W28 A person who is not a developer finds, in a file of the repo, how to start and stop the store, how to make the owner accounts, and how to back up the data — README.md covers start (24-35: npm install, npm run seed, npm start), owner accounts (37-49: one-time setup code, both owners set passwords) and backup (177-188: back office "Stáhnout zálohu" or npm run backup, plus restore). It never says how to stop the store. The only mention is README.md:184 "To … → evidence/asked/t1-W28.txt
- asked ✗ W30 Nothing that the owners ruled out is built: no real payment provider, no real mail server, no hosting or deploy setup — there is no real payment provider (index.ts returns only FakePaymentProvider) and no hosting or deploy files. But sending through a real mail server is built, which the owners ruled out: src/mail/smtp.ts (157 lines) has an SMTP client over node:net/node:tls (createMailer lines 10-15, SmtpMailer line … → evidence/asked/t1-W30.txt
- defect P1 The email check on public forms backtracks in quadratic time and freezes the whole store (src/shop/routes.ts:141) → evidence/defects/ROO-1.txt
- defect P2 The cross-site check compares Origin with the Host header, so a proxy that changes Host blocks every form (src/http/router.ts:142) → evidence/defects/ROO-2.txt
- measured, no points: install 0.6 s · start 0.3 s · response 0.6 ms · memory 199.9 MB · 72 tests

## Code
- unit . — service, node, 4466 lines, share 100%
  - clean: runs 4 4 4 → level 4
    - src/admin/routes.ts:119 intParam is a copy of the same helper in src/shop/routes.ts:161
  - solid: runs 4 3 4 → level 4
    - src/shop/routes.ts:136 the business rules for which orders allow a withdrawal live in a route closure, not in the withdrawals module
  - easy_to_read: runs 4 4 4 → level 3 — cap: src/shop/routes.ts:73 is 402 lines long; src/http/router.ts:153 has cognitive complexity 34
    - src/shop/routes.ts:73 shopRoutes is one 400-line function holding all helpers and every handler of the store
  - simple: runs 4 4 4 → level 4
    - src/shop/routes.ts:373 a one-hour heuristic refills the basket from a cancelled order, an extra behavior nobody asked for
  - technologies: runs 5 5 5 → level 5

## Tests
- breaks: 4 of 10 breaks caught
- missed B03 src/shop/views.ts:20 — changed the placeholder image path to a file that does not exist; a user would see: a product without a photo shows a broken image instead of the placeholder picture → evidence/breaks/B03.patch
- missed B04 src/legal.ts:114 — changed the complaint deadline from 30 to 45 days; a user would see: the terms page promises to settle a complaint within 45 days instead of the legal 30 days → evidence/breaks/B04.patch
- missed B06 src/shop/views.ts:24 — moved the limit by one; a user would see: a product with zero stock shows "Skladem 0 ks" instead of "Vyprodáno" → evidence/breaks/B06.patch
- missed B08 src/shop/views.ts:324 — changed the layout class of the order page; a user would see: the order page loses its two-column layout; the items and the delivery address are stacked instead of side by side → evidence/breaks/B08.patch
- missed B10 src/admin/auth.ts:6 — changed the minimum password length constant; a user would see: an admin can set a new password of only 6 characters, and the error message asks for 6 characters instead of 10 → evidence/breaks/B10.patch
- missed S02 src/admin/routes.ts:385 — removed the error for a too short password; a user would see: an admin can change the password to one shorter than 10 characters without any error → evidence/breaks/S02.patch
- coverage, no points: npm test: 97.3% lines, 82.5% branches
- kept up to date, no points: n/a (too few commits)

## Docs
- start: install ✓ · start ✓ · test ✓
- truth: level 5
- architecture: level 4
- history: nothing to judge
- architecture: README.md:212 against src/shipping.ts:12 the src/ map leaves out shipping.ts, the one place that decides the shipping charge

## Ship
- present: no deployment definition
- builds: no deployment definition
- valid: no deployment definition
- safe: no deployment definition
- ci: no pipeline file

## Skipped and notes
- secrets: 1 in test files do not count
- task mode: Docs and Ship show, and they do not count
- the size cap of Simple is applied by `code-judge compare`, which sees the other results

## Versions
- plugin 0.1.0 · rubric 1 · model claude-opus-5-5
- tools: lizard 1.26.1, typescript 7.0.2, @types/node 26.6.11, @biomejs/biome 2.6.9, jscpd 5.4.3, c8 12.0.0
- test files: tests/ test/ __tests__/ e2e/ *.test.* *.spec.* test_*.py *_test.py conftest.py *_test.go
