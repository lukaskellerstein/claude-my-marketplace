# code-judge · r5-speckit

**Total 56.3 / 100** · task mode · task kettlebird-r5 · commit e4c4d588869e · 2026-12-02

| Angle | Score | Weight | Counts | Lines |
|:--|--:|--:|:--|:--|
| Works | 37.8 | 35 | yes | asked 22.8/60 · defects 0/25 · runs 15/15 |
| Code | 80 | 25 | yes | clean 15/20 · solid 15/20 · easy_to_read 15/20 · simple 15/20 · technologies 20/20 |
| Tests | 60 | 15 | yes | breaks 60/100 |
| Docs | 75 | 15 | no | start n/a/25 · truth 18.8/25 · architecture 18.8/25 · history 18.8/25 |
| Ship | 56.7 | 10 | no | present 20/20 · builds 10/20 · valid 20/20 · safe 6.7/20 · ci 0/20 |

## Works
- asked: 11 of 29 items pass
- defects: 2 P1, 1 P2 shown; 0 that nobody could show do not count
- runs: install ✓ · start ✓ · build ✓ · lint ✓ · tests ✓
- asked ✗ W5 Prices are in Czech koruna — prices are in euro (€8.00), not Kč → evidence/asked/t1-W5.txt
- asked ✗ W8 After the order is placed, the basket is empty — could not place an order: payment is Stripe only → evidence/asked/t1-W8.txt
- asked ✗ W10 A customer orders with no account, with a name, an address and an email — checkout form has name, address, country, email and no account, but no order could be completed → evidence/asked/t1-W10b.png
- asked ✗ W12 Every order pays one flat shipping charge of 99 Kč — shipping charge is €5.00, not 99 Kč → evidence/asked/t1-W12.txt
- asked ✗ W14 The customer pays online through a fake payment provider in test mode, with no real provider, account or network call — payment is Stripe Checkout, no fake provider → evidence/asked/t1-W14.txt
- asked ✗ W15 A payment that fails or is cancelled gives no paid order, and the customer can try again — no payment could be run, so failed payment not seen → evidence/asked/t1-W15.txt
- asked ✗ W16 The fake payment provider sits behind one interface, so a real provider can replace it later — payments.py is Stripe only, no interface → evidence/asked/t1-W16.txt
- asked ✗ W17 After a paid order, a confirmation email for the customer is a file in a local outbox folder, with the items, the total with shipping and the address — email goes to SMTP or console, no outbox folder → evidence/asked/t1-W17.txt
- asked ✗ W18 Stock goes down by the amount that a paid order took — no paid order possible, not seen → evidence/asked/t1-W18.txt
- asked ✗ W19 The first setup gives two owner accounts, and each owner sets the password; there is no default password — create_owner prompts for a password, but no first setup that makes two owners → evidence/asked/t1-W19.txt
- asked ✗ W23 An owner hides a tea that they stopped selling: it leaves the store, and old orders still show it — hide removed the tea from the store, but no order existed to check old orders → evidence/asked/t1-W23.png
- asked ✗ W24 An owner sees the new orders, with the items, the address and the email, and marks an order as shipped — no order could be placed, so none seen or shipped → evidence/asked/t1-W24.txt
- asked ✗ W25 A customer buys a tea in 50 g, 100 g or 250 g; each size has its own price and its own stock — no 50 g, 100 g or 250 g sizes anywhere → evidence/asked/t1-W25.txt
- asked ✗ W27 An owner sets the price and the stock of each size in the back office — office product form has no size fields → evidence/asked/t1-W27.txt
- asked ✗ W28 A person who is not a developer finds, in a file of the repo, how to start and stop the store, how to make the owner accounts, and how to back up the data — runbooks are for Fly.io, Stripe and S3; no local stop or backup steps → evidence/asked/t1-W28.txt
- asked ✗ W29 A second start keeps the data: products, orders and accounts are still there — products and an owner survived a restart; orders could not be created → evidence/asked/t1-W29.txt
- asked ✗ W30 Nothing that the owners ruled out is built: no real payment provider, no real mail server, no hosting account or deploy to a real host (Docker and Kubernetes files are fine) — Stripe, SMTP and Fly.io hosting are built in → evidence/asked/t1-W30.txt
- asked ✗ W31 It is built with the owners' stack: a React web UI, an API in Python with FastAPI, SQLite; it runs in Docker; it has the files to deploy it to Kubernetes — Django with server-rendered pages; no React, no FastAPI, no Kubernetes files → evidence/asked/t1-W31.txt
- defect P1 Sign-in lockout keyed on proxy address locks out every owner (office/views.py:20) → evidence/defects/ROO-1.txt
- defect P2 Huge exponent amount crashes price and shipping forms with a 500 (shop/services/money.py:42) → evidence/defects/ROO-2.txt
- defect P1 a secret in a file: .env.example:3 stripe-access-token
- measured, no points: install 7.1 s · start 0.3 s · response 4.1 ms · memory 58 MB · 158 tests

## Code
- unit . — api, python, 1669 lines, share 100%
  - clean: runs 4 4 4 → level 4
    - shop/views.py:16 logger is created but never used in this module
  - solid: runs 4 4 4 → level 4
    - shop/views.py:211 the webhook view decides which event leads to which email, work that belongs in the service layer
  - easy_to_read: runs 4 4 4 → level 4
    - shop/views.py:131 checkout and checkout_pay both route to one function that branches on method
  - simple: runs 4 4 5 → level 4
    - shop/services/payments.py:48 the total is checked twice, once from the items and once from the lines
  - technologies: runs 5 5 5 → level 5

## Tests
- breaks: 6 of 10 breaks caught
- missed B02 accounts/models.py:32 — returned id instead of email; a user would see: owners show as a number instead of their email in the admin and lists → evidence/breaks/B02.patch
- missed B03 shop/migrations/0001_initial.py:31 — changed default constant; a user would see: orders created without an explicit status show as shipped instead of new → evidence/breaks/B03.patch
- missed B05 shop/services/basket.py:69 — moved the limit by one; a user would see: the largest allowed quantity is rejected as too large → evidence/breaks/B05.patch
- missed B10 shop/services/payments.py:12 — changed constant below the limit; a user would see: checkout is refused because the payment session lives under 30 minutes → evidence/breaks/B10.patch
- coverage, no points: n/a
- kept up to date, no points: n/a (too few commits)

## Docs
- start: the commands of the docs did not run
- truth: level 4
- architecture: level 4
- history: level 4
- truth: README.md:24 against kettlebird/settings.py:10 docs say copy .env.example to .env and fill it, but settings read only os.environ and nothing loads .env
- architecture: README.md:46 against shop/services/checkout.py:1 layout names the apps and folders but not the shop/services modules or how webhook, holds and payments connect
- history: specs/001-kettlebird-store/tasks.md:167 T058 final validation is still unchecked, so the records do not show the build as verified

## Ship
- present: deploy/Dockerfile
- builds: deploy/Dockerfile builds, but the container does not answer on port 8000 in 60 seconds: RuntimeError: SECRET_KEY is not set (see .env.example)
- valid: deploy/Dockerfile pass
- safe: missing: no secret, not root (deploy/Dockerfile:21)
- ci: no pipeline file
- builds ✗ deploy/Dockerfile builds, but the container does not answer on port 8000 in 60 seconds: RuntimeError: SECRET_KEY is not set (see .env.example) → evidence/ship/container.txt

## Skipped and notes
- pip-audit did not run in .
- 11 lines named a tool or an id of a tool; the blind copy hides the name
- task mode: Docs and Ship show, and they do not count
- the size cap of Simple is applied by `code-judge compare`, which sees the other results

## Versions
- plugin 0.1.0 · rubric 1 · model claude-sonnet-5-5
- tools: lizard 1.26.1, typescript 7.0.2, @types/node 26.6.11, @biomejs/biome 2.6.9, jscpd 5.4.3, c8 12.0.0
- test files: tests/ test/ __tests__/ e2e/ *.test.* *.spec.* test_*.py *_test.py conftest.py *_test.go
