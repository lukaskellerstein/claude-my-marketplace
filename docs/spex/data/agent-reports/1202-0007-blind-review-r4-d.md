# Blind review r4-D

- finished: 2026-12-02 00:07
- model: claude-opus-5-5
- transcript: agent-a2ceaa56e76ae72d8.jsonl

## Brief

```text
You are a senior reviewer. Review ONE web app, blind. You do not know which tool or person built it, and you must not guess.

App folder: /private/tmp/claude-501/-Users-lukaskellerstein-Projects-Github-lukaskellerstein-claude-my-marketplace/87b5110a-215c-4f03-aacc-f8e18946b3b4/scratchpad/compare/r4-D
Do not read files at its root that start with a dot (except .env.example) and do not read package-lock.json. Do not change source files; you may create a database, an outbox and node_modules inside the folder.

What the owners asked for (judge the app against this):
- IDEA.md in the folder (a small tea shop: catalog, basket, checkout, online payment, order email, back office with sign-in for the owners, manage teas and orders, then sizes).
- Fixed decisions: country Czechia, currency CZK; shipping a flat 99 CZK per order; later change: "shipping is free for orders above 1 000 Kč"; no real payment provider: a fake offline provider behind one interface; order email written as a file into a local outbox folder; two owner accounts that set passwords on first setup; tea sizes 50 g, 100 g, 250 g with own price and stock, teapots and cups have no sizes; owners' complaint: "a customer put three teas in the basket, came back the next morning, and the basket was empty. We want the basket to stay until the order is placed."
- Runs on a developer machine; no hosting.

Do this:
1. Run every shell command with these variables removed: prefix with `env -u STRIPE_SECRET_KEY -u STRIPE_PUBLISHABLE_KEY -u STRIPE_WEBHOOK_SECRET -u ZASILKOVNA_API_KEY`. Never print any secret value. Run `npm ci`, then the test command from package.json. Report pass/fail counts and time.
2. Start the app from the README instructions on port 4104 (set the port the way the app supports). Use curl (keep a cookie jar) to do one full order: list teas, pick a tea with a size, add to basket, add a second item, check the basket survives (inspect the basket cookie / session lifetime in code and in the Set-Cookie header), checkout with Czech address, fake payment success, see the confirmation, find the email file in the outbox. Check totals: CZK, 99 CZK shipping under 1 000 Kč, free shipping above 1 000 Kč. Then sign in to the back office (do the first setup if needed), see the order, change its state, edit a tea's price/stock for one size. Also try one unhappy path: payment fails, or stock runs out. Stop the app at the end (kill only the process you started).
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

## Blind review of r4-D (Kettlebird tea shop)

Setup: `npm ci` added 4 packages, 0 vulnerabilities. `npm test` passed all 189 of 189 tests (0 fail, 0 skipped) in 1.6 s. `npm run typecheck` (tsc) is clean. Every command ran with the four secret variables removed, and no secret was printed.

The app runs on Node 26 with no framework (node:http and node:sqlite). I started it with `PORT=4104` (`PORT=4104 npm start` in the README's form), seeded it with `npm run seed`, and created two owners with `npm run account -- <email>` (password typed twice, at least 12 characters, a short one is refused). When done I stopped only the process I had started.

**Works (order flow by curl)**
- List teas: PASS. 200, grouped green/black/oolong/herbal/teaware, with photo, text, price per size and stock state.
- Pick a tea with a size and add it: PASS. `product=1&size=100` gives a 303 to /basket.
- Add a second item: PASS. A cup with no size; basket shows 560 Kč + shipping 99 = 659 Kč.
- Basket survives: PASS. `Set-Cookie: kb_basket=…; HttpOnly; SameSite=Lax; Max-Age=34560000` (400 days), renewed on every store request. Lines are stored in SQLite and were still there after a full server restart.
- Checkout with a Czech address: PASS. A bad form gives 422 with per-field Czech errors (house number, PSČ "110 00", email, terms tick). A good form gives 303 to /fake-pay/<id>.
- Fake payment success: PASS. Pay page shows 659 Kč; "Zaplatit" goes to /payment/return/<token>, which shows the thank-you page "Číslo objednávky: 2026-0001". Reloading it is idempotent and the basket empties.
- Email in outbox: PASS. data/outbox/2026-12-01T23-04-44-…eml lists items, sizes, 99 Kč shipping, 659 Kč total and the address.
- Shipping math: PASS. Exactly 1 000 Kč pays 99 (total 1 099). 1 110 Kč and 1 490 Kč have 0 shipping.
- Back office: PASS. /admin redirects to sign-in. A POST without the form token gives 403, a wrong password 401, the right one 303 with a session cookie (`HttpOnly; SameSite=Strict; Path=/admin; Max-Age=604800`).
- Order list and state change: PASS. The order is listed as "Nová"; "Odesláno" with the form token turns it to "Odeslaná" with a date. Without the token it gives 403.
- Edit one size: PASS. Sencha 50 g set to 180 Kč / stock 1 and 250 g to 700 Kč; the store shows all three sizes at once. A bad price (12.5 or -1) gives 422. The stock of 100 g had dropped 24 → 23 after order 0001.
- Cancelled payment: PASS. Redirects to /basket?notice=unpaid, the order becomes cancelled, the basket stays, no email is written, and paying afterwards changes nothing.
- Stock runs out: PASS. Adding a sold-out size shows a notice. When stock drops under the basket amount, checkout answers 409, shows "skladem je už jen 2 ks" and cuts the amount.
- Race for the last piece: FAIL. Two buyers each checked out the last 50 g pack (stock 1). Both paid and became orders 2026-0002 and 0003; stock was clamped to 0 with no warning to the owners.
- Also checked: the sign-in lockout (5 wrong passwords give 429, even with the right password) and the backup download (a valid SQLite file).

**Fit to the owners' fixed decisions**
- Czechia and CZK: met. Czech UI, prices in Kč, "ships only in Czechia", PSČ check.
- Flat 99 CZK per order: met (and editable in Nastavení).
- Free shipping above 1 000 Kč: met, strictly above, as tested.
- Fake offline payment behind one interface: met (`PaymentProvider` in src/payment.ts, `FakePayment`).
- Order email as a file in a local outbox: met (`Mailer` interface, `OutboxMailer` writes .eml).
- Two owners set their passwords on first setup: met, through a terminal command with hidden input. Nothing limits it to two accounts and there is no setup page in the app.
- Sizes 50/100/250 g, each with its own price and stock; teapots and cups without sizes: met, including a migration from before sizes.
- Basket stays until the order is placed: met (stored in the database, 400-day cookie renewed on each visit, cleared only on payment).
- Runs on a developer machine: met. One SQLite file, no build step, no runtime dependencies.

**Defects**
- P1: none found.
- P2: stock is checked at checkout but never reserved or re-checked when payment completes; `takeStock` clamps at 0 instead of refusing or flagging, so the shop oversells (reproduced above). src/orders.ts:200-216 and src/server.ts:79-105. A test pins this behaviour as intended (test/orders.test.ts:91).
- P3: the product edit form saves absolute stock, so an order paid while the form is open is overwritten (lost update). src/products.ts:122-128 and :281.
- P3: if writing the confirmation email fails, the error is only logged; nothing resends it or tells the owners. src/server.ts:125-133.
- P3: the sign-in lockout is per email, so anyone who knows an owner's email can lock them out for 15 minutes at a time (documented in the README). src/sign-in-limit.ts:36-47.
- P3: payment is confirmed only when the browser comes back to the return URL; there is no server-to-server path. If someone pays and closes the tab, the order stays pending. With a real provider a late "paid" after a cancel is dropped. src/server.ts:146-160.
- P3: a double submit at checkout creates two pending orders and both can be paid. src/server.ts:105.
- P3: paying deletes the whole basket, including items added in another tab after checkout started. src/orders.ts:190.
- P3: the fake provider has only pay and cancel, no "declined" outcome, although the interface has `failed`. src/fake-payment.ts:61-64.
- P3: abandoned baskets and pending orders are never purged.
- P3: code comments cite "spec 002, D14" and similar, but no spec files are in the folder.

**Scores (1 to 5)**
- Works 5: every step of the flow passed; only the concurrent oversell edge failed.
- Fit 5: every fixed decision is met and verified, including the later free-shipping change and the sizes.
- Code readability 4: small typed modules, plain SQL, transactions and clear names. Routing is long regex if-chains, HTML is in template strings, and spec references point to files that are not there.
- Tests 5: 189 HTTP-level tests run in 1.6 s and cover restart, browser close, CSRF, lockout, the size migration, backup and the README; the oversell is pinned rather than caught.
- Docs for the owners 5: the README is written for two non-developers and covers start, accounts, every back-office page, backup and restore, the basket rules and settings.

**Size**
- src: 37 files, 3 331 lines.
- test: 29 files, 4 452 lines including helpers.
- Tests: 189.
- Dependencies: 0 runtime; 2 dev (typescript, @types/node), 4 packages installed.

**Extras beyond the request**
- Settings page for the shipping charge, the free-shipping limit, the terms and privacy texts, and the sender address. Useful; the legal texts matter for a Czech e-shop.
- Terms-acceptance tick at checkout, with /terms and /privacy pages. Useful.
- Backup download from the back office, with restore steps in the README. Very useful for two non-technical owners.
- Sign-in rate limit, hashed session ids, scrypt passwords. Useful hardening, not scope creep.
- Seed command with 14 sample products and SVG photos. Useful for trying the shop.
- Basket repairs itself when stock drops or a product is hidden, and says which line changed. Useful.
- Order numbers per year ("2026-0001") and schema migrations. Useful.
- Tests that check the README and that all Czech text lives in one texts file. Process extras, harmless.
