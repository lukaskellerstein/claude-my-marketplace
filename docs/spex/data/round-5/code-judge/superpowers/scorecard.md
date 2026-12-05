# code-judge · r5-superpowers

**Total 63.9 / 100** · task mode · task kettlebird-r5 · commit b172685e95ac · 2026-12-02

| Angle | Score | Weight | Counts | Lines |
|:--|--:|--:|:--|:--|
| Works | 69.7 | 35 | yes | asked 43.5/60 · defects 15/25 · runs 11.3/15 |
| Code | 70 | 25 | yes | clean 15/20 · solid 10/20 · easy_to_read 10/20 · simple 15/20 · technologies 20/20 |
| Tests | 40 | 15 | yes | breaks 40/100 |
| Docs | 39.6 | 15 | no | start 8.3/25 · truth 12.5/25 · architecture 18.8/25 · history 0/25 |
| Ship | 0 | 10 | no | present 0/20 · builds 0/20 · valid 0/20 · safe 0/20 · ci 0/20 |

## Works
- asked: 21 of 29 items pass
- defects: 1 P1, 0 P2 shown; 0 that nobody could show do not count
- runs: install ✓ · start ✓ · build n/a · lint ✗ · tests ✓
- asked ✗ W2 Each tea shows a photo, a short text, a price, and if it is in stock — photo, text and price show on the product page, but nothing shows that a tea is in stock; only out of stock is marked → evidence/asked/t1-W2.png
- asked ✗ W5 Prices are in Czech koruna — prices show as "120.00 EUR"; currency is EUR (CURRENCY=EUR), not CZK → evidence/asked/t1-W1.png
- asked ✗ W12 Every order pays one flat shipping charge of 99 Kč — flat shipping on every order is 4.90 EUR (default 490 cents), not 99 Kc → evidence/asked/t1-W6c.png
- asked ✗ W17 After a paid order, a confirmation email for the customer is a file in a local outbox folder, with the items, the total with shipping and the address — the confirmation email is only printed to the server log; no outbox folder or file exists → evidence/asked/t1-W17.txt
- asked ✗ W19 The first setup gives two owner accounts, and each owner sets the password; there is no default password — no first setup; accounts come from ADMIN_USERS in .env, whose example holds passwords change-this-long-password and change-this-too; they work → evidence/asked/t1-W19.txt
- asked ✗ W28 A person who is not a developer finds, in a file of the repo, how to start and stop the store, how to make the owner accounts, and how to back up the data — README has start (npm start), accounts (ADMIN_USERS in .env) and backup (copy data/), but no way to stop the store → evidence/asked/t1-W28.txt
- asked ✗ W30 Nothing that the owners ruled out is built: no real payment provider, no real mail server, no hosting account or deploy to a real host (Docker and Kubernetes files are fine) — real Stripe provider (api.stripe.com) and real Resend mail (api.resend.com) are built, and README has a Going live section → evidence/asked/t1-W30.txt
- asked ✗ W31 It is built with the owners' stack: a React web UI, an API in Python with FastAPI, SQLite; it runs in Docker; it has the files to deploy it to Kubernetes — plain Node http server with server-rendered pages and node:sqlite; no React, no FastAPI, no Dockerfile, no Kubernetes files → evidence/asked/t1-W31.txt
- defect P1 A payment that arrives after the 60 minute expiry is taken but the order stays cancelled (src/orders.js:96) → evidence/defects/ROO-1.txt
- runs ✗ lint: 1 errors under the neutral config → evidence/runs/lint-errors.txt
- measured, no points: install 0 s · start 0.3 s · response 0.4 ms · memory 143.6 MB · 38 tests

## Code
- unit . — service, node, 828 lines, share 100%
  - clean: runs 4 4 4 → level 4
    - src/views.js:8 a second money formatter, cents, beside money in mailer.js
  - solid: runs 3 2 3 → level 3
    - src/app.js:65 handle does routing, cookies, parsing, uploads, payment and admin forms in one function
  - easy_to_read: runs 3 3 3 → level 3
    - src/app.js:65 a 200 line handler with a chain of method and path tests needs a second read
  - simple: runs 4 4 4 → level 4
    - src/app.js:74 per-request closures rebuild the response helpers on every call
  - technologies: runs 5 5 5 → level 5

## Tests
- breaks: 4 of 10 breaks caught
- missed B03 src/server.js:23 — removed the exit when no admin users are set; a user would see: the server starts without any admin users instead of stopping with the setup message → evidence/breaks/B03.patch
- missed B04 src/server.js:42 — skipped the call that expires pending orders; a user would see: unpaid pending orders never expire, so their stock stays held → evidence/breaks/B04.patch
- missed B05 src/views.js:41 — turned the image condition around; a user would see: products with a photo show an empty placeholder and products without one show a broken image → evidence/breaks/B05.patch
- missed B06 src/payments.js:59 — webhook parsing throws instead of returning null; a user would see: a webhook call to the fake payment provider fails with a server error → evidence/breaks/B06.patch
- missed B07 src/orders.js:72 — reversed the sort order; a user would see: the admin order list shows the oldest orders first instead of the newest → evidence/breaks/B07.patch
- missed B08 src/payments.js:22 — product name sent in upper case; a user would see: the card checkout page shows product names in capitals → evidence/breaks/B08.patch
- coverage, no points: npm test: 88.4% lines, 75.7% branches
- kept up to date, no points: n/a (too few commits)

## Docs
- start: install ✗ not in the docs · start ✗ · test ✓
- truth: level 3 (capped from 5: 3 of 20 references lead nowhere (README.md:9 .env, README.md:32 data/, README.md:49 data/))
- architecture: level 4
- history: nothing to judge
- start ✗ install: the docs give no install command
- start ✗ start: `npm start` the process stopped:  | ADMIN_USERS is not set. Add a line like this to the .env file: |   ADMIN_USERS=anna:a-long-password,tom:another-long-password → evidence/docs/start.log
- architecture: README.md:57 against src/server.js:1 lists the src modules but omits server.js (entry point) and db.js, and does not say how the modules connect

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
