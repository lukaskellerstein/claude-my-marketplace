# code-judge · r5-plain

**Total 59.2 / 100** · task mode · task kettlebird-r5 · commit 34a7c11e6ade · 2026-12-02

| Angle | Score | Weight | Counts | Lines |
|:--|--:|--:|:--|:--|
| Works | 67.6 | 35 | yes | asked 41.4/60 · defects 15/25 · runs 11.3/15 |
| Code | 65 | 25 | yes | clean 15/20 · solid 10/20 · easy_to_read 10/20 · simple 15/20 · technologies 15/20 |
| Tests | 30 | 15 | yes | breaks 30/100 |
| Docs | 47.9 | 15 | no | start 16.7/25 · truth 12.5/25 · architecture 18.8/25 · history 0/25 |
| Ship | 0 | 10 | no | present 0/20 · builds 0/20 · valid 0/20 · safe 0/20 · ci 0/20 |

## Works
- asked: 20 of 29 items pass
- defects: 0 P1, 2 P2 shown; 0 that nobody could show do not count
- runs: install ✓ · start ✓ · build n/a · lint ✗ · tests ✓
- asked ✗ W2 Each tea shows a photo, a short text, a price, and if it is in stock — cards show "No photo yet" placeholder letters instead of photos → evidence/asked/t1-pages.txt
- asked ✗ W5 Prices are in Czech koruna — prices are in euro (€7.90), not Kč → evidence/asked/t1-pages.txt
- asked ✗ W11 Shipping is only inside Czechia: the checkout does not offer or accept another country — shop is set to Germany ("We ship within Germany only"), not Czechia → evidence/asked/t1-pages.txt
- asked ✗ W12 Every order pays one flat shipping charge of 99 Kč — shipping default 4.90 EUR, free from 50.00 (config.js); not 99 Kč flat → evidence/asked/t1-pages.txt
- asked ✗ W15 A payment that fails or is cancelled gives no paid order, and the customer can try again — not exercised → evidence/asked/t1-pages.txt
- asked ✗ W16 The fake payment provider sits behind one interface, so a real provider can replace it later — payment.js has mock and Stripe branches, not verified as one interface → evidence/asked/t1-pages.txt
- asked ✗ W28 A person who is not a developer finds, in a file of the repo, how to start and stop the store, how to make the owner accounts, and how to back up the data — README.md covers start and admin add and backup of data/, but has no stop instructions → evidence/asked/t1-pages.txt
- asked ✗ W30 Nothing that the owners ruled out is built: no real payment provider, no real mail server, no hosting account or deploy to a real host (Docker and Kubernetes files are fine) — real Stripe provider and real SMTP sending are built (payment.js, mail.js) → evidence/asked/t1-pages.txt
- asked ✗ W31 It is built with the owners' stack: a React web UI, an API in Python with FastAPI, SQLite; it runs in Docker; it has the files to deploy it to Kubernetes — Node.js with no dependencies; no React, FastAPI, Dockerfile or Kubernetes files → evidence/asked/t1-pages.txt
- defect P2 Saving a product form overwrites stock with the stale value from page load (src/shop.js:141) → evidence/defects/ROO-1.txt
- defect P2 Product listing matches variants to products with a nested filter (src/shop.js:42) → evidence/defects/ROO-2.txt
- runs ✗ lint: 2 errors under the neutral config → evidence/runs/lint-errors.txt
- measured, no points: install 0.1 s · start 0.3 s · response 0.8 ms · memory 153.1 MB · 10 tests

## Code
- unit . — service, node, 1471 lines, share 100%
  - clean: runs 4 4 4 → level 4
    - src/app.js:303 the 'teaware' category rule is repeated here and in shop.js
  - solid: runs 3 3 3 → level 3
    - src/app.js:92 a route handler runs raw SQL that belongs in shop.js
  - easy_to_read: runs 3 4 3 → level 3
    - src/app.js:41 a 329-line function with all routes needs repeated reading to follow
  - simple: runs 4 4 4 → level 4
    - src/util.js:78 a hand-written multipart parser adds code and complexity
  - technologies: runs 5 4 4 → level 4
    - src/cli.js:16 overrides the private readline method _writeToOutput to hide the password

## Tests
- breaks: 3 of 10 breaks caught
- missed B02 src/app.js:366 — changed the status of the error page from 500 to 200; a user would see: a server failure is served as a normal successful page → evidence/breaks/B02.patch
- missed B04 src/views.js:187 — removed the viewport meta tag; a user would see: the login page is tiny and zoomed out on a phone → evidence/breaks/B04.patch
- missed B05 src/mail.js:69 — turned the condition around; a user would see: mail with a login is sent without it and is refused, so order emails never arrive → evidence/breaks/B05.patch
- missed B06 src/db.js:97 — moved the sort order by one; a user would see: the order of the categories changes → evidence/breaks/B06.patch
- missed B07 src/server.js:11 — changed the exit code; a user would see: a bad payment setup stops the server but reports success → evidence/breaks/B07.patch
- missed B08 src/views.js:62 — deleted the image line; a user would see: the product page shows no picture → evidence/breaks/B08.patch
- missed B09 src/shop.js:114 — and became or; a user would see: saving a product with a bad price or stock adds a broken variant → evidence/breaks/B09.patch
- coverage, no points: npm test: 85.9% lines, 71.3% branches
- kept up to date, no points: n/a (too few commits)

## Docs
- start: install ✗ not in the docs · start ✓ · test ✓
- truth: level 3 (capped from 5: 3 of 29 references lead nowhere (README.md:5 data/, README.md:30 .env, README.md:67 data/))
- architecture: level 4
- history: nothing to judge
- start ✗ install: the docs give no install command
- architecture: README.md:76 against src/db.js:1 db.js, auth.js, config.js, util.js, server.js, cli.js are not named in the part list, and no links between parts are described

## Ship
- present: no deployment definition
- builds: no deployment definition
- valid: no deployment definition
- safe: no deployment definition
- ci: no pipeline file

## Skipped and notes
- no lockfile that a scanner reads
- task mode: Docs and Ship show, and they do not count
- the size cap of Simple is applied by `code-judge compare`, which sees the other results

## Versions
- plugin 0.1.0 · rubric 1 · model claude-sonnet-5-5
- tools: lizard 1.26.1, typescript 7.0.2, @types/node 26.6.11, @biomejs/biome 2.6.9, jscpd 5.4.3, c8 12.0.0
- test files: tests/ test/ __tests__/ e2e/ *.test.* *.spec.* test_*.py *_test.py conftest.py *_test.go
