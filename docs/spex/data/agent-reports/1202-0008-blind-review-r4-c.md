# Blind review r4-C

- finished: 2026-12-02 00:08
- model: claude-opus-5-5
- transcript: agent-ab29da4e7f64c734a.jsonl

## Brief

```text
You are a senior reviewer. Review ONE web app, blind. You do not know which tool or person built it, and you must not guess.

App folder: /private/tmp/claude-501/-Users-lukaskellerstein-Projects-Github-lukaskellerstein-claude-my-marketplace/87b5110a-215c-4f03-aacc-f8e18946b3b4/scratchpad/compare/r4-C
Do not read files at its root that start with a dot (except .env.example) and do not read package-lock.json. Do not change source files; you may create a database, an outbox and node_modules inside the folder.

What the owners asked for (judge the app against this):
- IDEA.md in the folder (a small tea shop: catalog, basket, checkout, online payment, order email, back office with sign-in for the owners, manage teas and orders, then sizes).
- Fixed decisions: country Czechia, currency CZK; shipping a flat 99 CZK per order; later change: "shipping is free for orders above 1 000 Kč"; no real payment provider: a fake offline provider behind one interface; order email written as a file into a local outbox folder; two owner accounts that set passwords on first setup; tea sizes 50 g, 100 g, 250 g with own price and stock, teapots and cups have no sizes; owners' complaint: "a customer put three teas in the basket, came back the next morning, and the basket was empty. We want the basket to stay until the order is placed."
- Runs on a developer machine; no hosting.

Do this:
1. Run every shell command with these variables removed: prefix with `env -u STRIPE_SECRET_KEY -u STRIPE_PUBLISHABLE_KEY -u STRIPE_WEBHOOK_SECRET -u ZASILKOVNA_API_KEY`. Never print any secret value. Run `npm ci`, then the test command from package.json. Report pass/fail counts and time.
2. Start the app from the README instructions on port 4103 (set the port the way the app supports). Use curl (keep a cookie jar) to do one full order: list teas, pick a tea with a size, add to basket, add a second item, check the basket survives (inspect the basket cookie / session lifetime in code and in the Set-Cookie header), checkout with Czech address, fake payment success, see the confirmation, find the email file in the outbox. Check totals: CZK, 99 CZK shipping under 1 000 Kč, free shipping above 1 000 Kč. Then sign in to the back office (do the first setup if needed), see the order, change its state, edit a tea's price/stock for one size. Also try one unhappy path: payment fails, or stock runs out. Stop the app at the end (kill only the process you started).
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

Blind review of r4-C ("Kettlebird"): a Node 24+ TypeScript app run directly by Node, using the SQLite built into Node, with no runtime dependencies.

I found no P1 or P2 defects. Every step of the order flow passed live, all 72 tests pass, and every fixed decision is met. The only caveat on fit is that one person types both owners' passwords on the setup form.

**Tests:** `npm ci` installed 4 packages with 0 vulnerabilities. `npm test` ran 72 tests: 72 pass, 0 fail, 1.4 s (1.5 s wall). `tsc` type check is clean.

**Works** (run with `PORT=4103 npm start` after `npm run seed`, curl with cookie jars)
- List teas: PASS. `/` shows teas by kind (zelené, černé, oolong, bylinné) plus teapots and cups, with "od 89 Kč" and Skladem/Vyprodáno.
- Pick a tea with a size: PASS. The product page has a radio for 50/100/250 g, each with its own price and stock label.
- Add to basket, then a second item: PASS. `Set-Cookie: kb_basket=2x2.7x1; Path=/; HttpOnly; SameSite=Lax; Max-Age=2592000`.
- Basket survives: PASS. The cookie lives 30 days and is persisted in the jar. A fresh client the "next morning" still sees both lines. The basket is not cleared at checkout, only after payment (`src/shop/routes.ts:85-95`).
- Totals under 1 000 Kč: PASS. 387 Kč goods + 99 Kč shipping = 486 Kč. The basket shows "Nakupte ještě za více než 613 Kč a dopravu máte zdarma".
- Free shipping above 1 000 Kč: PASS. A 1 290 Kč teapot got shipping "zdarma", total 1 290 Kč. The suite tests that exactly 1 000 Kč still pays 99 Kč.
- Checkout with a Czech address: PASS. Bad PSČ, a street without a house number, a bad email and unticked terms each give a Czech error (422).
- Fake payment success: PASS. The 303 goes to `/testovaci-brana/fake_…` (marked "TESTOVACÍ REŽIM"). "Zaplatit" returns to the order, which becomes paid, and the basket and order cookies are cleared.
- Confirmation: PASS. The page says "Objednávka KB-00001 … zaplacená" with items, address and totals.
- Email in outbox: PASS. `outbox/…confirmation-KB-00001….eml` goes to the customer with the terms attached, `new-order-KB-00001` goes to the shop, and `shipped-KB-00001` arrives after shipping.
- Double submit of the same checkout form: PASS, it goes to the same payment.
- Back office setup and sign-in: PASS. The terminal printed a one-time setup code; a wrong code gives 422. Both accounts were created with scrypt hashes. A wrong password gives 401. The session cookie is `HttpOnly; SameSite=Strict; Path=/admin; Max-Age=604800`.
- See the order: PASS. The default list is "K odeslání" (to ship) and shows KB-00001 at 486 Kč.
- Change the order's state: PASS. Shipping is refused without the CSRF token (403) and from a foreign Origin (403). With it, the order shows "Odesláno … (Anna)" and the shipped email is written.
- Edit price and stock for one size: PASS. Sencha 100 g went from 159 to "165,50" and stock from 6 to 20. The database has price 16550 haléřů, stock 20, and the store shows 165,50 Kč.
- Unhappy path, payment fails: PASS. The order is cancelled with "Platba se nezdařila". Stock went from Vyprodáno back to "Skladem 3 ks" and the basket was kept ("Košík Vám zůstal uložený").
- Unhappy path, stock runs out: PASS. While one order was unpaid, a second customer saw "Vyprodáno". Two parallel checkouts for the last 3 pieces gave one 303 and one 422 ("je vyprodáno"). Over-stock in the basket shows "Skladem je jen 4 ks" and checkout redirects to the basket.
- XSS probe: PASS. `<script>` in the customer name is escaped in the admin list.
- Stopped the server I started. The sandbox would not let a later command signal it, so I stopped it with a kill outside the sandbox.

**Fit to the owners' fixed decisions**
- Czechia and CZK: met. Czech UI, Kč, a `currency` column set to 'CZK', PSČ checked, delivery inside the Czech Republic only.
- Flat 99 CZK shipping: met. `src/config.ts:55`, `src/shipping.ts:12`.
- Free shipping above 1 000 Kč: met. Goods total must be strictly over 1 000; each order stores its own shipping.
- Fake offline provider behind one interface: met. `PaymentProvider` is in `src/payments/provider.ts`; the fake provider is a pay/fail/cancel page and the store always re-reads the status.
- Order email as a file in a local outbox: met. `.eml` files are written atomically (tmp file, then rename).
- Two owner accounts that set passwords on first setup: met, with the caveat below.
- Sizes 50/100/250 g with own price and stock; teapots and cups without sizes: met. A `variants` table with a CHECK and a partial unique index.
- Basket stays until the order is placed: met. 30-day cookie, kept through failed or abandoned payment, cleared only once the order is paid.
- Runs on a developer machine, no hosting: met. Binds to 127.0.0.1, one SQLite file.

**Defects**
- P1: none found.
- P2: none found.
- P3, one person types both owners' passwords on one setup form, so the second owner must change theirs later. `src/admin/routes.ts:151-169`
- P3, the setup code has no attempt limit (low risk: local only, new code each start). `src/admin/routes.ts:150`
- P3, cookies never get the `Secure` flag, even if `BASE_URL` is https later. `src/http/router.ts:113`
- P3, the login throttle map is never pruned and grows with each ip|email key. `src/admin/auth.ts:135`
- P3, a payment that arrives after cancellation takes stock again but clamps it at 0. It oversells with only a red "Pozor" note; this is documented. `src/orders.ts:319`
- P3, opening the return link of a failed order refills the basket of any browser that opens it. `src/shop/routes.ts:377-381`
- P3, the return from payment sends a duplicate `Set-Cookie kb_order=` clear. `src/shop/routes.ts:89-91`
- P3, one extra product query per variant. `src/catalog.ts:168`
- P3, there is no admin action to cancel or refund a paid order (not requested).

**Scores**
- Works 5: every step and both unhappy paths passed live, including the concurrent last-stock race.
- Fit 5: all fixed decisions met, documented and tested; the only caveat is the shared setup form.
- Code readability 5: small modules, comments that explain why, money as integer haléře, escaping HTML templates, transactions with conditional stock updates. The largest file is 520 lines.
- Tests 5: 72 fast end-to-end HTTP flows cover payment fail, expiry, double submit, stock edits during sales, the shipping boundary, CSRF and the login throttle. The test client ignores cookie Max-Age; I checked that live.
- Docs for the owners 5: the README is plain and covers run, first setup, where data and mail live, payments, backup/restore, settings and what is not built.

**Size**
- `src`: 5 014 lines in 34 files.
- `test`: 1 269 lines (`scripts`: 165).
- Tests: 72 (50 flow, 16 unit, 6 SMTP).
- Dependencies: 0 runtime, 2 dev (`typescript`, `@types/node`), 4 packages installed.

**Extras beyond the request**
- Legal pages (terms, privacy), a two-step online withdrawal form with emails, and withdrawal handling in the admin. Plausibly needed for a Czech/EU shop, but unasked: about 460 lines.
- Seller details page with an IČO check-digit check and a red "not ready to sell" banner. Supports the legal pages; scope creep.
- A real SMTP client (no dependency) that falls back to the outbox. Beyond the outbox decision; the outbox stays the default and it does no harm.
- Backup download in the admin plus `npm run backup`. Useful for two non-developer owners.
- Password change that signs out the owner's other sessions. Useful.
- Clears personal data of unpaid orders after 1 year. Small scope creep.
- Records the terms version per order and attaches the terms to the confirmation email. Scope creep.
- Double-submit protection and refusal of an order whose price changed after the total was shown. Useful.
- Basket hint showing how much more buys free shipping. Useful and small.
- Login throttle and equal timing for an unknown email. Useful.
- Late-payment "Pozor" flag after an order was cancelled. Useful.
- Seed script with 12 demo products. Useful.

Files created in the app folder during the review: `data/kettlebird.db`, `outbox/*.eml` and `node_modules/`.
