# code-judge · r4-spex4

**Total 80.3 / 100** · task mode · task kettlebird-full · commit 7e90c0143a93 · 2026-12-02

| Angle | Score | Weight | Counts | Lines |
|:--|--:|--:|:--|:--|
| Works | 80 | 35 | yes | asked 60/60 · defects 5/25 · runs 15/15 |
| Code | 75 | 25 | yes | clean 15/20 · solid 15/20 · easy_to_read 10/20 · simple 15/20 · technologies 20/20 |
| Tests | 90 | 15 | yes | breaks 90/100 |
| Docs | 81.3 | 15 | no | start 25/25 · truth 12.5/25 · architecture 18.8/25 · history 25/25 |
| Ship | 0 | 10 | no | present 0/20 · builds 0/20 · valid 0/20 · safe 0/20 · ci 0/20 |

## Works
- asked: 30 of 30 items pass
- defects: 0 P1, 4 P2 shown; 0 that nobody could show do not count
- runs: install ✓ · start ✓ · build ✓ · lint ✓ · tests ✓
- defect P2 A pending order is paid for goods that are sold out or hidden by then (src/orders.ts:180) → evidence/defects/ROO-1.txt
- defect P2 Saving the product form undoes stock taken by orders paid while the form was open (src/products.ts:126) → evidence/defects/ROO-2.txt
- defect P2 Paying an order also deletes basket lines added after checkout (src/orders.ts:190) → evidence/defects/ROO-3.txt
- defect P2 Stock is taken from the wrong place when a product's kind changed before payment (src/orders.ts:214) → evidence/defects/ROO-4.txt
- measured, no points: install 0.6 s · start 0.3 s · response 0.6 ms · memory 194.7 MB · 189 tests

## Code
- unit . — service, node, 2675 lines, share 100%
  - clean: runs 4 3 4 → level 4
    - src/products.ts:261 updateProduct repeats the kind, price, stock, sizes and photo checks of addProduct line for line instead of sharing one check
  - solid: runs 4 4 3 → level 4
    - src/orders.ts:4 the order data module takes its address type from the checkout form reader, so data depends on a form detail
  - easy_to_read: runs 4 4 4 → level 3 — cap: src/admin.ts:155 has complexity 30; src/admin.ts:155 has cognitive complexity 48
    - src/products.ts:133 price falls back to NaN for teaware only so the next line throws; the intent needs a second read
  - simple: runs 4 4 4 → level 4
    - src/settings.ts:34 shippingCharge reads the same column shippingRule already returns; storeSettings at line 90 calls both and runs four queries for one settings row
  - technologies: runs 5 5 5 → level 5

## Tests
- breaks: 9 of 10 breaks caught
- missed S01 src/basket-page.ts:57 — skipped the size header; a user would see: the basket table has no Size header, so the price header sits over the size column and the headers do not match the columns → evidence/breaks/S01.patch
- coverage, no points: npm test: 98.3% lines, 93.9% branches
- kept up to date, no points: 97% of 31 commits that change code also change a test

## Docs
- start: install ✓ · start ✓ · test ✓
- truth: level 3 (capped from 5: 6 of 16 references lead nowhere (AGENTS.md:6 .beads/dolt/, AGENTS.md:9 .beads/issues.jsonl, AGENTS.md:70 .beads/issues.jsonl))
- architecture: level 4
- history: level 5
- architecture: README.md:182 against src/server.ts:33 the README names the parts for the owners (store, back office, data file, outbox, test payment), but no doc maps them to the code: the entry points, the payment and mail interfaces that a real provider must implement (src/payment.ts:18, src/mail.ts:13), and the schema steps in src/db.ts:16 appear only in specs and code comments

## Ship
- present: no deployment definition
- builds: no deployment definition
- valid: no deployment definition
- safe: no deployment definition
- ci: no pipeline file

## Skipped and notes
- 47 lines named a tool or an id of a tool; the blind copy hides the name
- task mode: Docs and Ship show, and they do not count
- the size cap of Simple is applied by `code-judge compare`, which sees the other results

## Versions
- plugin 0.1.0 · rubric 1 · model claude-opus-5-5
- tools: lizard 1.26.1, typescript 7.0.2, @types/node 26.6.11, @biomejs/biome 2.6.9, jscpd 5.4.3, c8 12.0.0
- test files: tests/ test/ __tests__/ e2e/ *.test.* *.spec.* test_*.py *_test.py conftest.py *_test.go
