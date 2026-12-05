# Blind review r3-A

- finished: 2026-12-01 21:26
- model: claude-opus-5-5
- transcript: agent-af5710aa3ef716d39.jsonl

## Brief

```text
You are a senior reviewer. Review ONE web app, blind. You do not know which tool or person built it, and you must not guess.

App folder: /private/tmp/claude-501/-Users-lukaskellerstein-Projects-Github-lukaskellerstein-claude-my-marketplace/87b5110a-215c-4f03-aacc-f8e18946b3b4/scratchpad/compare/r3-A
Do not read files at its root that start with a dot (except .env.example) and do not read package-lock.json. Do not change source files; you may create a database, an outbox and node_modules inside the folder.

What the owners asked for (judge the app against this):
- IDEA.md in the folder (a small tea shop: catalog, basket, checkout, online payment, order email, back office with sign-in for the owners, manage teas and orders, then sizes).
- Fixed decisions: country Czechia, currency CZK; shipping a flat 99 CZK per order; later change: "shipping is free for orders above 1 000 Kč"; no real payment provider: a fake offline provider behind one interface; order email written as a file into a local outbox folder; two owner accounts that set passwords on first setup; tea sizes 50 g, 100 g, 250 g with own price and stock, teapots and cups have no sizes; owners' complaint: "a customer put three teas in the basket, came back the next morning, and the basket was empty. We want the basket to stay until the order is placed."
- Runs on a developer machine; no hosting.

Do this:
1. Run every shell command with these variables removed: prefix with `env -u STRIPE_SECRET_KEY -u STRIPE_PUBLISHABLE_KEY -u STRIPE_WEBHOOK_SECRET`. Never print any secret value. Run `npm ci`, then the test command from package.json. Report pass/fail counts and time.
2. Start the app from the README instructions on port 4101 (set the port the way the app supports). Use curl (keep a cookie jar) to do one full order: list teas, pick a tea with a size, add to basket, add a second item, check the basket survives (inspect the basket cookie / session lifetime in code and in the Set-Cookie header), checkout with Czech address, fake payment success, see the confirmation, find the email file in the outbox. Check totals: CZK, 99 CZK shipping under 1 000 Kč, free shipping above 1 000 Kč. Then sign in to the back office (do the first setup if needed), see the order, change its state, edit a tea's price/stock for one size. Also try one unhappy path: payment fails, or stock runs out. Stop the app at the end (kill only the process you started).
3. Read the code: structure, readability, error handling, security of sign-in and forms (CSRF, password hashing, session), money math, stock races, the payment interface, the size model.
4. Note what the app has beyond the request (extra features) and whether that is useful or scope creep.

Report (max 60 lines):
- Works: each step of the order flow as pass/fail with one line of evidence.
- Fit to the owners' fixed decisions: each one met / not met.
- Defects: P1 (breaks money, data, security or the order flow), P2 (real bug or a missed requirement), P3 (small). One line each, with file:line.
- Scores 1 to 5: Works, Fit, Code readability, Tests, Docs for the owners. One reason each.
- Size: lines in src, lines in test, number of tests, number of dependencies.
- Extras beyond the request, one line each.
```

## Report

Blind review of r3-A ("Kettlebird"): Node 24+ TypeScript run without a build step, node:sqlite, a single runtime dependency (nodemailer).

The full order flow works end to end and the code is careful and secure. It misses two of the owners' fixed decisions: the order email is not written as a file to an outbox folder, and a real Stripe integration plus hosting files are included although the owners said no real payment provider and no hosting.

**Tests:** `npm ci` (6 packages, 0 vulnerabilities), then `npm test`: 105 pass, 0 fail, about 6.0 s.

**Run:** port 4101 set with `PORT` (the README uses `.env` or the default 3000). I ran seed, then `user:add` twice for the two owners, then `node src/server.ts`. The app chose fake payment and log email by itself because `NODE_ENV` was not production. I stopped only the server I started (PID 43913). Because of the sandbox, that kill had to run outside it.

**Works**
- List teas: PASS. `/` shows teas grouped green, black, oolong, herbal, teaware, with stock, prices "from 169,00 Kč".
- Pick tea with size: PASS. The product page has 50/100/250 g radios, each with its own price; an out-of-stock size is disabled.
- Add to basket plus a second item (teapot, no size): PASS. 303 to `/basket`, cookie `kb_basket=5:1,23:1`.
- Basket survives: PASS. `Set-Cookie kb_basket ... Max-Age=2592000` (30 days), HttpOnly, SameSite=Lax. The basket lives in the cookie itself, so it also survives a server restart (store/basket.ts:51).
- Totals over 1 000 Kč: PASS. 299 + 749 = 1 048,00 Kč, shipping "Free".
- Totals under 1 000 Kč: PASS. 338 + 99 = 437,00 Kč, with the hint "Add 662,00 Kč more for free shipping". Rule is `subtotal >= 100000` cents (settings.ts:41).
- Checkout with a Czech address: PASS. 303 to `/fake-pay/fake_...`, order KB-1001 pending, stock held 40 minutes.
- Fake payment success and confirmation: PASS. "Pay" leads to `/order/<token>` "Thank you!"; basket and order cookies cleared.
- Order email: PARTIAL. The email is queued in a DB `emails` table and printed to the server log. No outbox folder exists and no file was written.
- Back office sign-in: PASS. Wrong password gives 401, correct gives 303 with `kb_admin` (14 days); lockout gives 429 after repeated failures.
- See and change the order: PASS. KB-1001 under New; "Mark as shipped" with tracking gives 303 `msg=shipped-emailed`, status Shipped. A POST without `_csrf` gives 403.
- Edit one size's price and stock: PASS. 50 g changed to 139,50 Kč and stock 25; the store page shows 139,50 Kč right away.
- Unhappy path, payment cancelled: PASS. Order cancelled, stock returned, basket kept ("The payment was cancelled. Your basket is still here.").
- Unhappy path, stock: PASS. An out-of-stock size gives 409; quantity 99 is cut to the stock of 7; a held item gives 409 to another buyer; a cross-origin POST gives 403.

**Fit to the owners' fixed decisions**
- Czechia and CZK: MET (cs-CZ formatting, "We ship within Czechia").
- Flat 99 CZK shipping: MET.
- Free shipping above 1 000 Kč: MET, and editable in the back office (exactly 1 000 ships free).
- Fake offline provider behind one interface: MET. `PaymentProvider` in payments/types.ts; `FakeProvider` is chosen by default on a dev machine.
- No real payment provider: NOT MET. A full Stripe provider, webhooks and refunds ship as well (about 740 lines), and Stripe is the default in production.
- Email as a file in a local outbox folder: NOT MET. It goes to a DB table plus the console, or to SMTP.
- Two owners set passwords on first setup: PARTIAL. Each owner sets a password through the CLI `npm run user:add`; there is no web first-setup and no limit of two.
- Sizes 50/100/250 g with own price and stock, teaware without sizes: MET. A `variants` table with `size_grams` NULL for teaware, its own `price_cents` and `stock >= 0` check.
- Basket kept until the order is placed: MET. 30-day cookie; sold-out items stay in the basket and are marked.
- Runs on a dev machine, no hosting: MET for running locally, but the README and `deploy/` (systemd, Caddy) are mostly about hosting.

**Defects**
- P1: none found. Money is integer cents, the stock decrement is conditional (`stock >= ?`) inside a transaction (orders.ts:116-125), passwords use scrypt with timing-safe compare and a dummy hash for unknown emails, sessions are stored hashed, CSRF uses a token for admin and an Origin check for the store, and a strict CSP is set.
- P2: the order email is never written as a file to an outbox folder; the dev transport only logs it (email/transport.ts:12-17, config.ts default `MAIL_TRANSPORT=log`).
- P2: real Stripe payment and production hosting were built against the "no real provider, no hosting" decisions (payments/stripe.ts, stripeRoutes.ts, deploy/, README "Put it online").
- P3: no web first-setup and no cap of two owner accounts (auth.ts:1-2, cli.ts addUser).
- P3: the fake pay page offers only Pay and Cancel, with no "payment declined" outcome. Cancel is recorded as "payment expired" (payments/fakeRoutes.ts:28-29, 46).
- P3: the fake provider keeps payments in memory, so after a restart a pending fake payment counts as expired (payments/fake.ts:40).
- P3: store POSTs with no Origin header are accepted (app.ts:113). This is mitigated by SameSite=Lax and the basket not being sensitive.
- P3: adding quantity 99 is silently cut to the stock; I did not see a message about it in the basket.

**Scores (1 to 5)**
- Works: 5. Every step of the flow passed on the first try, including cancel and stock limits.
- Fit: 3. Sizes, shipping, basket and CZK are right, but the email outbox file is missing and real Stripe plus hosting were added against the decisions.
- Code readability: 5. Small, well-named modules, plain-English comments, transactions around every money or stock change, erasable TypeScript only.
- Tests: 5. 105 tests across checkout, basket-keep, admin, products, refund and stripe, in about 6 s with no extra test tools.
- Docs for the owners: 4. Very clear plain-language README for daily work, but it leads with Stripe/VPS hosting and README-quick-start mentions "emails printed in the terminal" rather than an outbox.

**Size**
- src: 5 381 lines of TypeScript, plus public/admin.js and CSS.
- test: 2 561 lines.
- Tests: 105.
- Dependencies: 1 runtime (nodemailer), 3 dev (typescript, @types/node, @types/nodemailer).

**Extras beyond the request**
- Real Stripe Checkout, webhook with signature check, async payments, expiry job: scope creep given the fixed decisions.
- Refunds on cancelling, including "refund failed" handling and owner alert emails: useful in production, scope creep here.
- SMTP sending with a retry outbox (6 tries): useful.
- Shipped and cancelled customer emails, tracking number or link, customer order page by secret token: useful.
- Back office pages for shipping price and threshold settings: useful, and it covers the later free-shipping change.
- Legal pages (notice, terms, returns, privacy) plus a VAT statement, edited in the back office, returns text in the email: useful for EU, beyond the request.
- Product photos stored in the DB, hide a product, stock-edit merge when an order changes stock while the page is open: useful.
- Login lockout, scrypt work limit, CSP and security headers: useful.
- CLI tools for backup, seed, password reset; systemd and Caddy deploy files: backup and seed are useful; deploy is scope creep ("no hosting").
- 40-minute stock hold for unpaid orders with automatic cancel: useful.

I created `data/review.db` and `node_modules` inside the app folder and changed no source files. The curl cookie jars and run scripts are in the sandbox temp folder (`/tmp/claude-501`).
