# Blind review r3-B

- finished: 2026-12-01 21:26
- model: claude-opus-5-5
- transcript: agent-afbc2a177a3004265.jsonl

## Brief

```text
You are a senior reviewer. Review ONE web app, blind. You do not know which tool or person built it, and you must not guess.

App folder: /private/tmp/claude-501/-Users-lukaskellerstein-Projects-Github-lukaskellerstein-claude-my-marketplace/87b5110a-215c-4f03-aacc-f8e18946b3b4/scratchpad/compare/r3-B
Do not read files at its root that start with a dot (except .env.example) and do not read package-lock.json. Do not change source files; you may create a database, an outbox and node_modules inside the folder.

What the owners asked for (judge the app against this):
- IDEA.md in the folder (a small tea shop: catalog, basket, checkout, online payment, order email, back office with sign-in for the owners, manage teas and orders, then sizes).
- Fixed decisions: country Czechia, currency CZK; shipping a flat 99 CZK per order; later change: "shipping is free for orders above 1 000 Kč"; no real payment provider: a fake offline provider behind one interface; order email written as a file into a local outbox folder; two owner accounts that set passwords on first setup; tea sizes 50 g, 100 g, 250 g with own price and stock, teapots and cups have no sizes; owners' complaint: "a customer put three teas in the basket, came back the next morning, and the basket was empty. We want the basket to stay until the order is placed."
- Runs on a developer machine; no hosting.

Do this:
1. Run every shell command with these variables removed: prefix with `env -u STRIPE_SECRET_KEY -u STRIPE_PUBLISHABLE_KEY -u STRIPE_WEBHOOK_SECRET`. Never print any secret value. Run `npm ci`, then the test command from package.json. Report pass/fail counts and time.
2. Start the app from the README instructions on port 4102 (set the port the way the app supports). Use curl (keep a cookie jar) to do one full order: list teas, pick a tea with a size, add to basket, add a second item, check the basket survives (inspect the basket cookie / session lifetime in code and in the Set-Cookie header), checkout with Czech address, fake payment success, see the confirmation, find the email file in the outbox. Check totals: CZK, 99 CZK shipping under 1 000 Kč, free shipping above 1 000 Kč. Then sign in to the back office (do the first setup if needed), see the order, change its state, edit a tea's price/stock for one size. Also try one unhappy path: payment fails, or stock runs out. Stop the app at the end (kill only the process you started).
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

## r3-B review (Kettlebird: Node 24 with TypeScript type stripping, node:sqlite, server-rendered HTML)

The order flow is solid and well secured. But three of the owners' fixed decisions are missed: the email is not written to an outbox folder, a real payment provider (Stripe) is built in, and there is no first-setup screen for the owners. Out of the box the shop runs in EUR for Ireland with EUR shipping amounts, so CZK and the 99 CZK rule hold only after manual configuration.

**Tests:** `npm ci` OK (6 packages). `npm test`: 57 pass, 0 fail, 17 suites, about 0.5 s (0.6 s wall time).

**How I ran it:** I set `PORT=4102 COUNTRY=CZ CURRENCY=CZK LOCALE=cs-CZ` through environment variables, ran `npm run seed`, added owners with `npm run user add` twice, then `node src/main.ts`. The server was stopped at the end and the review data was deleted.

### Works
- Catalog: pass. `/` lists 12 products; a tea page shows 50/100/250 g as radio buttons, each with its own price and stock ("Only 3 left").
- Add a tea size and a second item: pass. `kb_basket=5:2,29:1` (tea 100 g and a teapot).
- Basket survives: pass. Set-Cookie has `HttpOnly; SameSite=Lax; Max-Age=2592000` (30 days, `src/basket.ts:16`). The basket is cleared only after the order is paid; after a cancelled payment it is "still here".
- Totals: pass, after I set shipping to 99 and the free-shipping limit to 1000 in admin Settings. 589 Kč gave 99 Kč shipping (688 total); 1 209 Kč gave free shipping.
- Checkout with a Czech address: pass. 303 to `/pay/test/<token>`; the address shows "Česko".
- Fake payment success and confirmation: pass. "Thank you for your order", Order 1001, totals in Kč.
- Order email: partial. It is queued in the `emails` table and printed to the server log. No file and no outbox folder exist.
- Admin sign-in: pass. A wrong password gives 401; the right one gives 303 and the cookie `Path=/admin; HttpOnly; SameSite=Lax; 14d`. A POST without the CSRF token gives 403; a cross-origin POST gives 403.
- See the order and change its state: pass. "To ship 1"; Mark as shipped with tracking leads to "Shipped", and the email status shows.
- Edit a size's price and stock: pass. The 100 g price went to 280 Kč. Stock was typed 30 with 25 shown and saved as a delta, then went to 28 after sales.
- Unhappy path, payment cancelled: pass. The order became cancelled, stock 100 g came back to 28, and the basket was kept.
- Unhappy path, stock runs out: pass. The basket was cut to the 2 in stock with a message. Two baskets raced for the last 2: the first checkout got 303, the second got 409 "sold out".

### Fit to the fixed decisions
- Czechia / CZK: met only with configuration. The defaults are `CURRENCY=EUR`, `COUNTRY=IE`, `en-IE` (`src/config.ts:62-64`). The README quickstart runs in EUR; only `.env.example` has CZK.
- Flat 99 CZK shipping: not met by default. The seeded value is 4.90 (`src/db.ts:155`); it is settable in admin.
- Free shipping above 1 000 Kč: met only with configuration. The setting exists, but the default is 50.00 (`src/db.ts:156`), so CZK demo baskets ship free. The rule is `>=` (an order of exactly 1 000 ships free); the request says "above".
- Fake offline payment behind one interface: partial. The `PaymentProvider` interface and fake provider exist, but a full Stripe integration is built in and required in production (`src/config.ts:84`).
- Email as a file in a local outbox folder: not met. It goes to the DB plus console, or SMTP (`src/mail.ts:30`).
- Two owner accounts set passwords on first setup: not met. There is no first-setup screen; users are added with the CLI, which takes any number of users (`src/auth.ts:1`).
- Sizes 50/100/250 g with their own price and stock; teapots and cups without sizes: met (`src/catalog.ts:7`, variants with `size_grams=0`).
- The basket stays until the order is placed: met. It is a 30-day cookie and stays until the order is paid. The README says it does not follow the customer to another device.
- Runs on a developer machine, no hosting: met. But the README spends many lines on hosting, Docker, Caddy and systemd.

### Defects
- P1: none found.
- P2 `src/mail.ts:30`: there is no outbox file; emails are only logged or sent over SMTP.
- P2 `src/config.ts:62-64` and `src/db.ts:155-156`: the defaults are EUR, Ireland, 4.90 shipping and free from 50, not CZK and 99 / 1 000. The seed prices are EUR-scale, so in CZK they read 7,90 Kč.
- P2 `src/auth.ts:1` and `src/cli.ts`: there is no owner first-setup flow and no limit of two accounts.
- P2 `src/config.ts:84`: production refuses the fake provider and requires Stripe, against "no real payment provider".
- P3 `src/basket.ts:93`: free shipping applies at `>=` the limit; the request says "above".
- P3 `src/payments.ts:38`: fake payment states live only in memory, so a restart turns open test payments into "expired" and the sweeper cancels them.
- P3 `src/routes/store.ts:261`: the fake pay POST needs only the order token (no CSRF token), but the app-wide Origin check still applies and the route exists only in fake mode.
- P3 `src/routes/admin.ts:97`: the login form has no CSRF token (the Origin check covers it in part).

### Code notes
The code is clear, with small modules and plain-language comments. Money is integer minor units throughout. Stock is reserved at checkout with `UPDATE ... WHERE stock >= ?` inside `BEGIN IMMEDIATE`, so races are safe. Admin stock edits are delta-based and clamped at 0. Passwords use scrypt with a timing-safe compare and a dummy hash for unknown emails. Session tokens are stored as SHA-256 hashes, there is a per-session CSRF token, a login rate limiter, CSP and frame headers, and graceful shutdown. Error handling is good: a failed payment start cancels the order, and email retries back off.

### Scores
- Works: 5. Every step of the flow passed by curl, including the stock race and the cancel path.
- Fit: 2. The outbox file, first setup and offline-only payment are missed, and CZK / 99 shipping are not the defaults.
- Code readability: 5. Small, well-commented modules with consistent integer money.
- Tests: 4. 57 fast tests cover units, orders and HTTP, but nothing covers the CZK or 99 / 1 000 rules.
- Docs for the owners: 3. Clear plain-language daily guide, but the quickstart gives EUR and much of it is about Stripe and hosting, which were not asked for.

### Size
- src: 3 835 lines (plus 42 in `public/admin.js`).
- test: 1 096 lines, 57 tests.
- Dependencies: 1 runtime (nodemailer), 3 dev (typescript, @types/node, @types/nodemailer).

### Extras beyond the request
- Full Stripe Checkout with webhook signature checks and idempotent refunds: scope creep against a fixed decision.
- SMTP sending with a retry outbox table and a "Send again" button: useful robustness, but not the asked file outbox.
- Full refund and cancel of a paid order with stock return: useful.
- Pending orders auto-cancel after about 30 minutes (sweeper): useful.
- Daily SQLite backups (keeps 14) and download of all data from the admin: useful for owners.
- Photo upload with in-browser resize: matches "each tea has a photo".
- Editable categories, an "About us" page and editable shipping settings: mildly useful.
- Dockerfile, Caddy and systemd docs, production config checks: scope creep, since no hosting was asked for.
- New-order alert email to the shop and an "on its way" shipped email with tracking: useful.
