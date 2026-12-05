# code-judge · r5-spex4.1

**Total 74.2 / 100** · task mode · task kettlebird-r5 · commit e4d77321b24b · 2026-12-02

| Angle | Score | Weight | Counts | Lines |
|:--|--:|--:|:--|:--|
| Works | 90 | 35 | yes | asked 60/60 · defects 15/25 · runs 15/15 |
| Code | 72.5 | 25 | yes | clean 15.1/20 · solid 10.2/20 · easy_to_read 12.2/20 · simple 20/20 · technologies 15.1/20 |
| Tests | 40 | 15 | yes | breaks 40/100 |
| Docs | 66.7 | 15 | no | start n/a/25 · truth 12.5/25 · architecture 12.5/25 · history 25/25 |
| Ship | 70 | 10 | no | present 20/20 · builds 10/20 · valid 20/20 · safe 20/20 · ci 0/20 |

## Works
- asked: 29 of 29 items pass
- defects: 0 P1, 2 P2 shown; 0 that nobody could show do not count
- runs: install ✓ · start ✓ · build ✓ · lint ✓ · tests ✓
- defect P2 Paying an earlier order wipes a basket changed since (frontend/src/basket.ts:80) → evidence/defects/FRO-1.txt
- defect P2 Adding a 101st line says Added but drops it (frontend/src/basket.ts:72) → evidence/defects/FRO-2.txt
- measured, no points: install 2.5 s · start 0.9 s · response 1.2 ms · memory 58.6 MB · 326 tests

## Code
- unit . — unknown, generic, 48 lines, share 2%
  - clean: runs 5 5 5 → level 5
  - solid: runs 5 5 5 → level 5
  - easy_to_read: runs 5 4 4 → level 4
    - scripts/test-docker.sh:55 the hard-coded photo name only matches if product 1, whose photo line 43 reads and line 44 overwrites, is that sample; the script never says so
  - simple: runs 5 5 5 → level 5
  - technologies: runs 5 5 5 → level 5
- unit backend — api, python, 1222 lines, share 42%
  - clean: runs 4 4 4 → level 4
    - kettlebird/office.py:51 the order_lines query and its mapping to OrderLine repeat orders.py line 251; confirmation.py line 15 has the same query again
  - solid: runs 3 3 3 → level 3
    - kettlebird/orders.py:38 the orders module also holds the shared input base class, text and email rules and clock that other features need
  - easy_to_read: runs 4 4 4 → level 4
    - kettlebird/office.py:16 NewOrder means a paid order waiting to ship, while NewProduct in the same back office means input for creating one
  - simple: runs 5 5 5 → level 5
  - technologies: runs 4 4 4 → level 4
    - kettlebird/orders.py:213 error detail is an object with a reason here but a plain string at line 352, so the API has no single error shape
- unit frontend — ui, node, 1632 lines, share 56%
  - clean: runs 4 4 4 → level 4
    - src/OfficeOrders.tsx:139 the list of order lines is a copy of the one in OrderPage.tsx line 37
  - solid: runs 3 4 3 → level 3
    - src/OfficeProducts.tsx:41 one file of 478 lines holds the request helper, file encoding, the product list, the new product page and the edit forms
  - easy_to_read: runs 4 4 4 → level 3 — cap: src/CheckoutPage.tsx:60 is 146 lines long
    - src/CheckoutPage.tsx:124 a long nested content function inside a 146 line component makes the reader jump between state, submit and markup
  - simple: runs 5 5 5 → level 5
  - technologies: runs 5 4 4 → level 4
    - src/OfficeProducts.tsx:69 form fields are read through elements.namedItem with type casts, while OfficeSignIn.tsx uses FormData

## Tests
- breaks: 4 of 10 breaks caught
- missed B03 frontend/src/BasketPage.tsx:31 — skipped a call; a user would see: an empty or invalid quantity stays in the basket field after leaving it, instead of the real quantity → evidence/breaks/B03.patch
- missed B05 frontend/src/OfficeOrders.tsx:117 — removed a line; a user would see: the office order page no longer shows when the order was paid → evidence/breaks/B05.patch
- missed B06 frontend/src/OfficeProducts.tsx:261 — changed a constant; a user would see: the button for a new product stays enabled while sending, so it can be submitted twice → evidence/breaks/B06.patch
- missed B09 frontend/src/OrderPage.tsx:41 — changed a constant; a user would see: the order page no longer shows the quantity and unit price of each line → evidence/breaks/B09.patch
- missed B10 backend/kettlebird/reset_password.py:25 — moved the limit by one; a user would see: a new password of exactly the minimum length is refused on reset → evidence/breaks/B10.patch
- missed S01 frontend/src/LegalPages.tsx:101 — changed a constant; a user would see: the terms page states a 30 day withdrawal period instead of 14 → evidence/breaks/S01.patch
- coverage, no points: n/a
- kept up to date, no points: n/a (too few commits)

## Docs
- start: the commands of the docs did not run
- truth: level 3 (capped from 4: 12 of 24 references lead nowhere (AGENTS.md:6 .beads/dolt/, AGENTS.md:9 .beads/issues.jsonl, AGENTS.md:70 .beads/issues.jsonl))
- architecture: level 3
- history: level 5
- truth: README.md:76 against backend/kettlebird/office_products.py:232 The docs say nothing is saved if stock changed while editing, but when the owner left the stock field untouched the price is saved and no refusal is given
- architecture: README.md:4 against backend/kettlebird/main.py:44 The web UI, API and SQLite are named, but no doc says that one app serves the API, the photos and the built UI, or what the backend and frontend units each do; payment and mail interfaces (main.py lines 37-38) are not described as parts

## Ship
- present: Dockerfile, compose.yaml, k8s/deployment.yaml, k8s/ingress.yaml
- builds: Dockerfile builds, but the container does not answer on port 8000 in 60 seconds: RuntimeError: Missing required settings: KETTLEBIRD_OWNER_EMAILS, KETTLEBIRD_SETUP_CODE. See README.md, or DEPLOY.md.
- valid: Dockerfile, compose.yaml, 6 manifests pass
- safe: no secret, not root, fixed tag
- ci: no pipeline file
- builds ✗ Dockerfile builds, but the container does not answer on port 8000 in 60 seconds: RuntimeError: Missing required settings: KETTLEBIRD_OWNER_EMAILS, KETTLEBIRD_SETUP_CODE. See README.md, or DEPLOY.md. → evidence/ship/container.txt

## Skipped and notes
- pip-audit gives no level: every known hole counts
- unit .: the signs for its kind disagree, so the kind is unknown
- 3 lines named a tool or an id of a tool; the blind copy hides the name
- task mode: Docs and Ship show, and they do not count
- the size cap of Simple is applied by `code-judge compare`, which sees the other results

## Versions
- plugin 0.1.0 · rubric 1 · model claude-sonnet-5-5
- tools: lizard 1.26.1, typescript 7.0.2, @types/node 26.6.11, @biomejs/biome 2.6.9, jscpd 5.4.3, c8 12.0.0
- test files: tests/ test/ __tests__/ e2e/ *.test.* *.spec.* test_*.py *_test.py conftest.py *_test.go
