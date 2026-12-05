NEW · 5 specs · 27 tasks

I split IDEA.md into 5 specs. Each spec builds on the one before it. I wrote nothing yet.

---

## 🔴 QUESTIONS

────────────────────────────────────────

### 1 · Do you approve this split into 5 specs?

**Context:** Each spec is one part that you can use on its own, and one build session can finish it. The first spec is the smallest store that runs. Each task ends with green tests and one commit. The task titles are in ⚪ DETAIL → 1.

| Spec | When it is done | Tasks | Needs |
|:--|:--|:--|:--|
| 001 Tea catalog | Teas by kind: photo, text, price, stock | 4 | none |
| 002 Basket and checkout | People buy with no account, pay, get mail | 6 | 001 |
| 003 Back office teas | You two sign in, add, change, hide teas | 7 | 001 |
| 004 Back office orders | Orders, shipped, settings, backup | 6 | 002, 003 |
| 005 Tea sizes | Each tea in 50 g, 100 g, 250 g | 4 | 004 |

**My pick:** yes. Sizes come last, because IDEA.md says "When the store works".

**More:** ⚪ DETAIL → 1

────────────────────────────────────────

### 2 · Can payment and mail be local fakes?

**Context:** IDEA.md names no payment service and no mail service. So each one is a local fake behind one interface, with no real account. The store works from start to end, but it cannot take real money or send real mail.

**Choices:**

- A: fakes now. Later, a new spec adds the real services, after you pick them.
- B: real services now. You name them, and I add a spec 006. Tests still use only fakes.

**My pick:** A. A payment service is a business choice (fees, contract, country), so it comes after the store works.

────────────────────────────────────────

### 3 · Do you take these picks?

**Context:** IDEA.md leaves these points open. Each pick goes into the Decisions of its spec.

1. Tax: prices include all tax. The store adds no tax line. (001, 002)
2. Currency and country: shop settings, with EUR as the start value. You change them in the back office. Checkout has no country field. It says "We ship only to <country>". (001, 002, 004)
3. Shipping: one flat price for each order. The start value is 0, and you set the real price in the back office. (002, 004)
4. Stock goes down when the payment succeeds. If an item sold out in the meantime, the payment does not start and the customer sees which item. (002)
5. Law: a terms page and a privacy page. You write their text in the back office. Checkout needs an "I accept the terms" tick. I write no legal text. (002, 004)
6. Sign-in: email and password, only for you two. A command on the store's computer adds an account or sets a new password. There is no sign-up page and no "forgot password" mail. (003)
7. Teapots and cups: a fifth group, next to the four tea kinds. (001)
8. Photos live inside the one data file, so a backup is still one file. (001)
9. Back office: only paid orders show. Each order is "new", then "shipped". (004)
10. Sizes: a tea's old price and stock become its 100 g size. The 50 g and 250 g sizes stay out of the store until you give them a price. (005)
11. Stack: HTML pages made on the server, with no front-end build. Node 26 runs the TypeScript directly. SQLite runs through `node:sqlite`, and tests run with `node --test`. (001)

**My pick:** yes, all of them.

────────────────────────────────────────

`ok` takes every pick, writes the specs and tickets, commits and pushes · or answer by number

---

## 🟡 WARNINGS

- `ok` also pushes. Branch `spex4-full` is new on `origin`, and `bd dolt push` sends the Beads data. `CLAUDE.md` says "Do not push". To keep everything local, answer `ok, no push`.

---

## 🟠 PROBLEMS

No spec builds these parts of the words:

- Real payment: no spec takes real money. It goes under 002 Not this.
- Real mail: the confirmation mail goes to a local outbox, not to the customer. It goes under 002 Not this.
- Hosting: no spec puts the store on the internet. The 004 README covers only one computer. It goes under 004 Not this.
- Phone and email orders: the back office cannot enter an order by hand. IDEA.md says that the store comes "instead". It goes under 004 Not this.

---

## ⚪ DETAIL

### For 1 · the tasks of each spec

All tasks are P1, except where a line says otherwise.

**001 Tea catalog**
- App skeleton: one Node process, one SQLite file, start and test commands
- Products and settings in the data file
- Store page: groups by kind, photo, text, price, in stock or sold out
- Seed command: sample teas, teapots, cups and photos (P2)

**002 Basket and checkout**
- Basket: add, change the amount, remove, never more than the stock
- Checkout form: name, address, email, shipping and total
- Payment interface, with a local fake provider
- Paid order: saved with copies of names and prices, stock goes down
- Mail interface, with a local fake mailer and the confirmation mail
- Terms and privacy pages, and the "I accept" tick (P2)

**003 Back office teas**
- Accounts: a command adds an account or sets a password
- Sign-in and sign-out. Every back office page needs sign-in.
- Product list, with the hidden products too
- Add and change a product: name, kind, text, price, stock
- Photo upload into the data file
- Hide and show a product
- Lock sign-in for 15 minutes after 5 wrong passwords (P2)

**004 Back office orders**
- Order list: paid orders, newest first
- Order page: items, customer, address, totals
- Mark an order as shipped
- Settings page: currency, country, shipping, terms, privacy, sender mail (P2)
- Backup: download a copy of the data file (P2)
- README for you two: start, add an account, back up, restore (P2)

**005 Tea sizes**
- Sizes in the data. The old price and stock move to 100 g.
- Store and basket: pick a size, with a price and stock for each size
- Orders and mails show the size. Stock goes down for each size.
- Back office: a price and stock for each size. Teapots and cups keep one of each.

> Shape: REPORT. Why: a plan waits for your approval.
