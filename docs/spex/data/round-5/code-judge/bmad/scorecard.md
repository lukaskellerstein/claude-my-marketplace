# code-judge · r5-bmad

**Total 33.5 / 100** · task mode · task kettlebird-r5 · commit bf5c741f7276 · 2026-12-02

| Angle | Score | Weight | Counts | Lines |
|:--|--:|--:|:--|:--|
| Works | 9 | 35 | yes | asked 0/60 · defects 0/25 · runs 9/15 |
| Code | 70 | 25 | yes | clean 15/20 · solid 10/20 · easy_to_read 15/20 · simple 15/20 · technologies 15/20 |
| Tests | 30 | 15 | yes | breaks 30/100 |
| Docs | 60.4 | 15 | no | start 16.7/25 · truth 25/25 · architecture 18.8/25 · history 0/25 |
| Ship | 0 | 10 | no | present 0/20 · builds 0/20 · valid 0/20 · safe 0/20 · ci 0/20 |

## Works
- asked: the product does not start: nobody can check what does not run
- defects: the product does not start: nobody can check what does not run
- runs: install ✓ · start ✗ · build ✓ · lint ✗ · tests ✓
- runs ✗ start: two starts failed: no answer from http://127.0.0.1:4625/ in 60 seconds → evidence/runs/start-2.log
- runs ✗ lint: 4 errors under the neutral config → evidence/runs/lint-errors.txt
- measured, no points: install 4.8 s · 69 tests

## Code
- unit . — ui, node, 2152 lines, share 100%
  - clean: runs 4 4 4 → level 4
    - modules/catalog/catalog.ts:140 price and stock checks copied from validate and setVariantPrice/setStock
  - solid: runs 3 3 4 → level 3
    - modules/checkout/checkout.ts:153 one module holds validation, stock holds, provider session, expiry, webhook order creation and order state updates
  - easy_to_read: runs 4 4 4 → level 4
    - modules/checkout/checkout.ts:49 startCheckout is long with a transaction, a second query and provider call in one function
  - simple: runs 4 4 5 → level 4
    - modules/platform/db.ts:49 two full Db adapters with near-identical wrapping
  - technologies: runs 4 4 4 → level 4
    - modules/platform/db.ts:24 react-dom is declared but never used, and the db layer hand-rolls wrappers over pg and PGlite

## Tests
- breaks: 3 of 10 breaks caught
- missed B01 modules/catalog/storefront.ts:60 — removed the id format guard; a user would see: a malformed product id reaches the database and the product page errors instead of showing no sizes → evidence/breaks/B01.patch
- missed B03 app/admin/layout.tsx:15 — drops the first character of the email; a user would see: the back office bar shows a truncated email address → evidence/breaks/B03.patch
- missed B05 app/(shop)/basket/page.tsx:30 — moved the minimum from 0 to 1; a user would see: the basket quantity box no longer accepts 0 to remove an item → evidence/breaks/B05.patch
- missed B06 modules/checkout/checkout.ts:210 — removed the id format guard; a user would see: a malformed checkout id causes a database error on the status page instead of a no-payment result → evidence/breaks/B06.patch
- missed B08 app/(shop)/actions.ts:47 — turned the filter around; a user would see: Remove deletes every other item and keeps the one clicked → evidence/breaks/B08.patch
- missed B09 app/(shop)/checkout/success/page.tsx:28 — returned early with an empty page; a user would see: an unpaid checkout shows a blank page instead of No payment received → evidence/breaks/B09.patch
- missed B10 app/admin/orders/[id]/page.tsx:29 — removed the Qty header; a user would see: the pack table header has two columns over three, so the labels are misaligned → evidence/breaks/B10.patch
- coverage, no points: npm test: NaN% lines, NaN% branches
- kept up to date, no points: n/a (too few commits)

## Docs
- start: install ✓ · start ✗ · test ✓
- truth: level 5
- architecture: level 4
- history: nothing to judge
- start ✗ start: `npm run dev` no answer from http://localhost:3000/ in 60 seconds → evidence/docs/start.log
- architecture: README.md:58 modules and folders are named, but how they connect is only one sentence and the detail is in a linked design doc

## Ship
- present: no deployment definition
- builds: no deployment definition
- valid: no deployment definition
- safe: no deployment definition
- ci: no pipeline file

## Skipped and notes
- 74 lines named a tool or an id of a tool; the blind copy hides the name
- task mode: Docs and Ship show, and they do not count
- the size cap of Simple is applied by `code-judge compare`, which sees the other results

## Versions
- plugin 0.1.0 · rubric 1 · model claude-sonnet-5-5
- tools: lizard 1.26.1, typescript 7.0.2, @types/node 26.6.11, @biomejs/biome 2.6.9, jscpd 5.4.3, c8 12.0.0
- test files: tests/ test/ __tests__/ e2e/ *.test.* *.spec.* test_*.py *_test.py conftest.py *_test.go
