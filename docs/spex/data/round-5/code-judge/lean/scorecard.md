# code-judge · r5-spex4.1-lean

**Total 69.4 / 100** · task mode · task kettlebird-r5 · commit eda27823d193 · 2026-12-02

| Angle | Score | Weight | Counts | Lines |
|:--|--:|--:|:--|:--|
| Works | 69 | 35 | yes | asked 60/60 · defects 0/25 · runs 9/15 |
| Code | 75.5 | 25 | yes | clean 15.1/20 · solid 15.1/20 · easy_to_read 12.7/20 · simple 17.6/20 · technologies 15.1/20 |
| Tests | 60 | 15 | yes | breaks 60/100 |
| Docs | 66.7 | 15 | no | start 16.7/25 · truth 12.5/25 · architecture 12.5/25 · history 25/25 |
| Ship | 80 | 10 | no | present 20/20 · builds 20/20 · valid 20/20 · safe 20/20 · ci 0/20 |

## Works
- asked: 29 of 29 items pass
- defects: 1 P1, 8 P2 shown; 0 that nobody could show do not count; 1 name the place of another finding and count one time
- runs: install ✓ · start ✓ · build ✗ · lint ✗ · tests ✓
- defect P1 Restoring a truncated backup succeeds and deletes current photos and mail (backend/app/backup.py:50) → evidence/defects/BAC-1.txt
- defect P2 A paid result arriving after 30 minutes is accepted and silently dropped (backend/app/settlement.py:78) → evidence/defects/BAC-2.txt
- defect P2 New orders page scans all order lines once per order (backend/app/admin_orders.py:46) [also ROO-1] → evidence/defects/BAC-3.txt
- defect P2 Clearing the basket quantity field snaps the old number back, so the new one is appended to it (frontend/src/pages/BasketPage.tsx:54) → evidence/defects/FRO-1.txt
- defect P2 Checkout shows Loading forever when the price quote fails (frontend/src/pages/CheckoutPage.tsx:31) → evidence/defects/FRO-2.txt
- defect P2 Two quick clicks on Add to basket add only one item (frontend/src/basket.ts:84) → evidence/defects/FRO-3.txt
- defect P2 Retrying a product save after a failed photo upload overwrites stock changed by orders (frontend/src/pages/admin/ProductForm.tsx:31) → evidence/defects/FRO-4.txt
- defect P2 Saving again after a failed photo upload undoes sold stock (frontend/src/pages/admin/ProductForm.tsx:56) → evidence/defects/ROO-2.txt
- defect P2 Basket quantity field cannot be cleared to type a new number (frontend/src/pages/BasketPage.tsx:48) → evidence/defects/ROO-3.txt
- runs ✗ build: the tsconfig of the project, with --strict: exit 1 in frontend → evidence/runs/build-frontend.txt
- runs ✗ lint: 1 errors under the neutral config → evidence/runs/lint-errors.txt
- measured, no points: install 2.6 s · start 1 s · response 2.4 ms · memory 59.2 MB · 43 tests

## Code
- unit . — unknown, generic, 32 lines, share 2%
  - clean: runs 5 5 5 → level 5
  - solid: runs 5 5 5 → level 5
  - easy_to_read: runs 5 5 5 → level 5
  - simple: runs 5 5 5 → level 5
  - technologies: runs 5 5 5 → level 5
- unit backend — api, python, 991 lines, share 50%
  - clean: runs 4 4 4 → level 4
    - app/admin.py:33 the no-control-characters pattern and the 1 to 100 text constraint are copied from the Text type in app/orders.py
  - solid: runs 4 4 4 → level 4
    - app/admin.py:162 one helper checks the image type, writes the file, updates the database and raises HTTP errors
  - easy_to_read: runs 4 4 4 → level 4
    - app/admin.py:76 the name _row does not say that it loads a product or raises 404
  - simple: runs 5 5 5 → level 5
  - technologies: runs 4 4 4 → level 4
    - app/orders.py:38 variant_id has no bounds at the edge, so an integer too large for SQLite fails inside the query as a server error instead of a 422
- unit frontend — ui, node, 956 lines, share 48%
  - clean: runs 4 4 4 → level 4
    - src/pages/CheckoutPage.tsx:36 builds the JSON POST request by hand, as basket.ts also does, while sendJson in admin/send.ts does the same job
  - solid: runs 4 4 4 → level 4
    - src/pages/admin/ProductForm.tsx:29 Editor holds form state, builds the request body, saves the product, uploads the photo and renders every field
  - easy_to_read: runs 4 4 4 → level 3 — cap: src/pages/admin/ProductForm.tsx:29 is 120 lines long
    - src/pages/admin/AdminArea.tsx:14 the name values hides that the function also calls preventDefault on the event
  - simple: runs 4 4 4 → level 4
    - src/api.ts:24 the ApiError class carries a status that no application code reads, so a plain Error would do
  - technologies: runs 5 4 4 → level 4
    - src/basket.ts:58 the external store snapshot is parsed on every render, so items is a new array each time and effects that depend on it run on every render

## Tests
- breaks: 6 of 10 breaks caught
- missed B03 frontend/src/pages/BasketPage.tsx:14 — removed a guard; a user would see: a sold-out product silently disappears from the basket instead of being marked → evidence/breaks/B03.patch
- missed B04 frontend/src/pages/admin/ProductForm.tsx:167 — skipped passing the loaded product; a user would see: changing a product opens an empty "Add a product" form → evidence/breaks/B04.patch
- missed B09 frontend/src/pages/CheckoutPage.tsx:66 — removed the browser's field checks; a user would see: an incomplete checkout form is sent and shows a server error instead of marking the field → evidence/breaks/B09.patch
- missed S01 frontend/src/pages/admin/ProductForm.tsx:114 — changed a constant of the price field; a user would see: an owner cannot type a price in the product form → evidence/breaks/S01.patch
- coverage, no points: n/a
- kept up to date, no points: n/a (too few commits)

## Docs
- start: install ✗ not in the docs · start ✓ · test ✓
- truth: level 3 (capped from 5: 6 of 10 references lead nowhere (AGENTS.md:6 .beads/dolt/, AGENTS.md:9 .beads/issues.jsonl, AGENTS.md:70 .beads/issues.jsonl))
- architecture: level 3
- history: level 5
- start ✗ install: the docs give no install command
- architecture: README.md:3 against backend/app/main.py:94 the parts are named (React UI, FastAPI API, SQLite, one image) but no current doc says that FastAPI serves the built React pages and photos or how the UI, API and data connect

## Ship
- present: Dockerfile, compose.yaml, k8s/deployment.yaml, k8s/kustomization.yaml
- builds: Dockerfile builds, and the container answers on port 8000
- valid: Dockerfile, compose.yaml, 4 manifests pass
- safe: no secret, not root, fixed tag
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
