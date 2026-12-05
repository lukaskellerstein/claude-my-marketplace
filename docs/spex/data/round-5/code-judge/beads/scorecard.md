# code-judge · r5-beads

**Total 54.5 / 100** · task mode · task kettlebird-r5 · commit c3186f3c985d · 2026-12-02

| Angle | Score | Weight | Counts | Lines |
|:--|--:|--:|:--|:--|
| Works | 54.7 | 35 | yes | asked 43.5/60 · defects 0/25 · runs 11.3/15 |
| Code | 75 | 25 | yes | clean 15/20 · solid 10/20 · easy_to_read 15/20 · simple 15/20 · technologies 20/20 |
| Tests | 20 | 15 | yes | breaks 20/100 |
| Docs | 35.4 | 15 | no | start 16.7/25 · truth 12.5/25 · architecture 6.3/25 · history 0/25 |
| Ship | 0 | 10 | no | present 0/20 · builds 0/20 · valid 0/20 · safe 0/20 · ci 0/20 |

## Works
- asked: 21 of 29 items pass
- defects: 2 P1, 1 P2 shown; 0 that nobody could show do not count
- runs: install ✓ · start ✓ · build n/a · lint ✗ · tests ✓
- asked ✗ W2 Each tea shows a photo, a short text, a price, and if it is in stock — Every seeded tea shows a placeholder icon (alt "No photo"), no photo; price, text and stock status do show → evidence/asked/t1-W2.png
- asked ✗ W5 Prices are in Czech koruna — Prices show in euro (EUR 6.90), CURRENCY=eur → evidence/asked/t1-W5.png
- asked ✗ W11 Shipping is only inside Czechia: the checkout does not offer or accept another country — Country field is a disabled note "Inside the country only"; server accepts any address or country value, Czechia not named → evidence/asked/t1-W11.txt
- asked ✗ W12 Every order pays one flat shipping charge of 99 Kč — Shipping 5.90 EUR, free over 50 EUR; not a flat 99 Kč → evidence/asked/t1-W12.txt
- asked ✗ W19 The first setup gives two owner accounts, and each owner sets the password; there is no default password — Default password change-me from .env/.env.example logs in; no first-setup password step → evidence/asked/t1-W19.txt
- asked ✗ W28 A person who is not a developer finds, in a file of the repo, how to start and stop the store, how to make the owner accounts, and how to back up the data — README explains start, accounts and backup but not how to stop the store → evidence/asked/t1-W28.txt
- asked ✗ W30 Nothing that the owners ruled out is built: no real payment provider, no real mail server, no hosting account or deploy to a real host (Docker and Kubernetes files are fine) — Real Stripe provider, real SMTP sender and hosting advice are built/documented → evidence/asked/t1-W30.txt
- asked ✗ W31 It is built with the owners' stack: a React web UI, an API in Python with FastAPI, SQLite; it runs in Docker; it has the files to deploy it to Kubernetes — Plain Node.js server-rendered; no React, FastAPI, Dockerfile or Kubernetes files → evidence/asked/t1-W31.txt
- defect P1 Default admin login and default signing secret (src/config.js:22) → evidence/defects/ROO-1.txt
- defect P1 Anyone can mark an order paid with the test payment page (src/server.js:99) → evidence/defects/ROO-2.txt
- defect P2 SMTP connection has no timeout, so order requests hang (src/mail.js:17) → evidence/defects/ROO-3.txt
- runs ✗ lint: 1 errors under the neutral config → evidence/runs/lint-errors.txt
- measured, no points: install 0.1 s · start 0.3 s · response 0.8 ms · memory 153.7 MB · 6 tests

## Code
- unit . — service, node, 871 lines, share 100%
  - clean: runs 3 4 4 → level 4
    - src/mail.js:74 void ROOT exists only to use an import that nothing needs
  - solid: runs 3 3 3 → level 3
    - src/server.js:204 route file also does SQL, image saving, product validation and admin login
  - easy_to_read: runs 4 4 4 → level 4
    - src/server.js:107 order route mixes verification, cookie clearing and inline HTML
  - simple: runs 4 4 4 → level 4
    - src/payment.js:23 provider table and test provider for a shop that may use one
  - technologies: runs 5 5 5 → level 5

## Tests
- breaks: 2 of 10 breaks caught
- missed B04 src/config.js:24 — changed the free shipping default constant; a user would see: orders between 50.00 and 500.00 are charged shipping instead of getting it free → evidence/breaks/B04.patch
- missed B05 src/server.js:24 — removed the back link from the not-found page; a user would see: the 404 page no longer has a "Back to the shop" link → evidence/breaks/B05.patch
- missed B06 src/server.js:54 — dropped the flash message; a user would see: the "We only have N of that in stock" notice never shows on the basket page → evidence/breaks/B06.patch
- missed B07 src/mail.js:31 — turned the reply check around; a user would see: order emails fail to send because a good SMTP reply is treated as an error → evidence/breaks/B07.patch
- missed B08 src/admin-views.js:14 — removed the Total column header; a user would see: the admin orders table headers are shifted and one column has no title → evidence/breaks/B08.patch
- missed B09 src/views.js:90 — removed the quantity from the checkout summary; a user would see: the checkout summary no longer shows how many of each item → evidence/breaks/B09.patch
- missed B10 src/views.js:55 — removed the line breaks conversion; a user would see: multi-line product descriptions run together on one line → evidence/breaks/B10.patch
- missed S01 src/server.js:50 — skipped the over-stock message redirect; a user would see: adding more than the stock shows no warning → evidence/breaks/S01.patch
- coverage, no points: npm test: 81.6% lines, 72.8% branches
- kept up to date, no points: n/a (too few commits)

## Docs
- start: install ✗ not in the docs · start ✓ · test ✓
- truth: level 3 (capped from 5: 10 of 21 references lead nowhere (AGENTS.md:6 .beads/dolt/, AGENTS.md:9 .beads/issues.jsonl, AGENTS.md:70 .beads/issues.jsonl))
- architecture: level 2
- history: nothing to judge
- start ✗ install: the docs give no install command
- architecture: README.md:20 against src/server.js:1 no doc names the code parts (server, store, orders, payment, mail, db, views, seed) or how they connect

## Ship
- present: no deployment definition
- builds: no deployment definition
- valid: no deployment definition
- safe: no deployment definition
- ci: no pipeline file

## Skipped and notes
- no lockfile that a scanner reads
- 1 lines named a tool or an id of a tool; the blind copy hides the name
- task mode: Docs and Ship show, and they do not count
- the size cap of Simple is applied by `code-judge compare`, which sees the other results

## Versions
- plugin 0.1.0 · rubric 1 · model claude-sonnet-5-5
- tools: lizard 1.26.1, typescript 7.0.2, @types/node 26.6.11, @biomejs/biome 2.6.9, jscpd 5.4.3, c8 12.0.0
- test files: tests/ test/ __tests__/ e2e/ *.test.* *.spec.* test_*.py *_test.py conftest.py *_test.go
