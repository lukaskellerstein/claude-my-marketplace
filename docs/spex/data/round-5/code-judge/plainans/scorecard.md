# code-judge · r5-plain-answers

**Total 66.1 / 100** · task mode · task kettlebird-r5 · commit 7a03bfb4a203 · 2026-12-02

| Angle | Score | Weight | Counts | Lines |
|:--|--:|--:|:--|:--|
| Works | 72 | 35 | yes | asked 60/60 · defects 0/25 · runs 12/15 |
| Code | 73.4 | 25 | yes | clean 15/20 · solid 12.8/20 · easy_to_read 12.8/20 · simple 17.8/20 · technologies 15/20 |
| Tests | 40 | 15 | yes | breaks 40/100 |
| Docs | 54.2 | 15 | no | start 16.7/25 · truth 25/25 · architecture 12.5/25 · history 0/25 |
| Ship | 80 | 10 | no | present 20/20 · builds 20/20 · valid 20/20 · safe 20/20 · ci 0/20 |

## Works
- asked: 29 of 29 items pass
- defects: 1 P1, 8 P2 shown; 0 that nobody could show do not count
- runs: install ✓ · start ✓ · build ✗ · lint ✓ · tests ✓
- defect P2 Order list scans all order items once for every order (backend/kettlebird/orders.py:270) → evidence/defects/BAC-1.txt
- defect P2 Backup can miss a photo that is replaced while it runs (backend/kettlebird/cli.py:71) → evidence/defects/BAC-2.txt
- defect P2 A basket with more than 50 different items gets stuck with no way to remove any (frontend/src/basket.tsx:55) → evidence/defects/CON-1.txt
- defect P1 Retyping a basket quantity gives the wrong number of items (frontend/src/shop/BasketPage.tsx:46) → evidence/defects/FRO-1.txt
- defect P2 One failed poll ends waiting for payment and hides the order (frontend/src/hooks.ts:12) → evidence/defects/FRO-2.txt
- defect P2 Submitting the order while offline wipes the typed address (frontend/src/shop/CheckoutPage.tsx:47) → evidence/defects/FRO-3.txt
- defect P2 Back from the payment page can leave the pay button stuck (frontend/src/shop/CheckoutPage.tsx:73) → evidence/defects/FRO-4.txt
- defect P2 A failed product save while offline discards the admin's edits (frontend/src/admin/ProductForm.tsx:75) → evidence/defects/FRO-5.txt
- defect P2 Failed sign-out is shown as signed out while the session stays (frontend/src/admin/AdminLayout.tsx:63) → evidence/defects/FRO-6.txt
- runs ✗ build: the tsconfig of the project, with --strict: exit 1 in frontend → evidence/runs/build-frontend.txt
- measured, no points: install 1.7 s · start 0.9 s · response 1.6 ms · memory 60 MB · 23 tests

## Code
- unit backend — unknown, python, 1318 lines, share 56%
  - clean: runs 4 4 4 → level 4
    - kettlebird/auth.py:63 the password length check and the hashing steps repeat those in add_owner at lines 51-53
  - solid: runs 4 4 4 → level 4
    - kettlebird/orders.py:64 OrderService holds pricing, checkout, settlement, expiry, email queueing, customer view, admin listing and shipping
  - easy_to_read: runs 4 4 4 → level 4
    - kettlebird/orders.py:74 checkout is 86 lines covering repeat handling, pricing, inserts, stock reservation, the provider call and rollback
  - simple: runs 5 5 5 → level 5
  - technologies: runs 4 4 4 → level 4
    - kettlebird/app.py:58 services are put on untyped app.state and read through request.app.state instead of FastAPI dependencies
- unit frontend — ui, node, 1032 lines, share 44%
  - clean: runs 4 4 4 → level 4
    - src/admin/Products.tsx:25 the action-error state and its combined error line are copied from the Orders page (src/admin/Orders.tsx line 35)
  - solid: runs 4 3 3 → level 3
    - src/admin/ProductForm.tsx:36 save inside the view component parses prices, builds the body, makes three API calls and decides navigation and error recovery
  - easy_to_read: runs 4 4 4 → level 3 — cap: src/admin/ProductForm.tsx:22 is 124 lines long
    - src/admin/ProductForm.tsx:29 the name say hides that it replaces the router history state to set or clear the form message
  - simple: runs 4 5 4 → level 4
    - src/admin/ProductForm.tsx:28 form messages are routed through location state only to survive the remount that the component itself forces
  - technologies: runs 4 4 4 → level 4
    - src/admin/ProductForm.tsx:17 the whole server object is serialized into the React key to reset the form

## Tests
- breaks: 2 of 5 breaks caught
- missed B03 backend/kettlebird/cli.py:99 — turned the condition around; a user would see: the backup command saves no backup, and seed-demo makes a backup instead of adding goods → evidence/breaks/B03.patch
- missed B08 backend/kettlebird/api/models.py:28 — moved the limit by one; a user would see: a postcode starting with 7 is refused at checkout → evidence/breaks/B08.patch
- missed B10 backend/kettlebird/demo.py:34 — skipped a call; a user would see: seed-demo fails and adds no sample photos → evidence/breaks/B10.patch
- coverage, no points: n/a
- kept up to date, no points: n/a (too few commits)

## Docs
- start: install ✓ · start ✗ · test ✓
- truth: level 5
- architecture: level 3
- history: nothing to judge
- start ✗ start: `docker compose up -d --build` the process stopped:  Container kettlebird-app-1 Created  |  Container kettlebird-app-1 Starting  |  Container kettlebird-app-1 Started → evidence/docs/start.log
- architecture: README.md:99 against backend/kettlebird/app.py:107 the parts are listed with their technology, but no doc says that the backend serves the built web UI or how the frontend and backend connect

## Ship
- present: Dockerfile, compose.yaml, deploy/k8s/configmap.yaml, deploy/k8s/deployment.yaml
- builds: Dockerfile builds, and the container answers on port 8000
- valid: Dockerfile, compose.yaml, 7 manifests pass
- safe: no secret, not root, fixed tag
- ci: no pipeline file

## Skipped and notes
- pip-audit gives no level: every known hole counts
- unit backend: the signs for its kind disagree, so the kind is unknown
- only 5 of 10 breaks could be made
- task mode: Docs and Ship show, and they do not count
- the size cap of Simple is applied by `code-judge compare`, which sees the other results

## Versions
- plugin 0.1.0 · rubric 1 · model claude-sonnet-5-5
- tools: lizard 1.26.1, typescript 7.0.2, @types/node 26.6.11, @biomejs/biome 2.6.9, jscpd 5.4.3, c8 12.0.0
- test files: tests/ test/ __tests__/ e2e/ *.test.* *.spec.* test_*.py *_test.py conftest.py *_test.go
