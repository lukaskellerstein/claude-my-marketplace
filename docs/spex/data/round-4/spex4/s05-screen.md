NEW · change to 002

In the same browser, nothing in the code empties a basket overnight. So I cannot point at a bug. The gap is in spec 002: it never promises that a basket survives a night, a closed browser or a store restart. The change makes that a rule and adds tests that prove it.

---

## 🔴 QUESTIONS

────────────────────────────────────────

### 1 · Do you approve this change to spec 002?

**Context:** The epic `kb-n11` (002 Basket and checkout) is closed. I reopen it and add 2 tasks.

1. What, new line: the basket stays until its order is paid, in the same browser.
2. A15: only 3 things take a line out: a paid order, the visitor, or a product that sells out or is hidden. The same browser finds the same basket the next day, after the browser closes, and after a store restart.
3. A16: each visit renews the basket cookie. A basket ends only after N days with no visit (question 2).
4. Task A, P1, "The basket lives through a night and a store restart": the tests for A15. If a test fails, the fix goes in this task.
5. Task B, P1, "Every visit renews the basket cookie": A16, and a README line for the owners.

**My pick:** yes.

**More:** ⚪ DETAIL → 1

────────────────────────────────────────

### 2 · How long does a basket wait with no visit?

**Context:** A cookie cannot last forever. Now the cookie lasts 30 days from the first "Do košíku", and a visit does not renew it. With task B, the basket ends only after this many days with no visit.

- A — 30 days: the same as now, and the same as the deferred cleanup ticket `kb-54d`.
- B — 400 days: the most that Chrome keeps a cookie. This is the closest to "until the order is placed".

**My pick:** B. A basket holds only product ids and amounts, with no personal data. The basket reads prices fresh from the products, so an old basket never shows an old price.

────────────────────────────────────────

### 3 · Can I leave out a basket that follows the customer to another device?

**Context:** The basket lives in one browser, through its cookie. Maybe the customer came back on a phone and not the laptop, or used a private window, or the cookies were cleared. Then no change here helps. That needs a customer account or a basket link by mail, and IDEA.md says customers need no account.

**My pick:** yes, leave it out. A README line explains it, so the owners can answer the customer. It is also a likely cause of the case in their message.

────────────────────────────────────────

---

## 🟡 WARNINGS

- Your `ok` includes a push. But the branch `spex4-full` has no upstream, so a plain `git push` will fail. I will stop there and show you the command. I will not create a remote branch on my own.

---

## ⚪ DETAIL

### For 1 · my picks, and what is left out

**My picks** (they go into 002 as D14):

- A visit is any store page, not only a basket change. So a customer who only looks around keeps the basket.
- D8 keeps its text, with a pointer to D14 for the cookie life.
- Law: no cookie banner. The basket cannot work without this cookie, so it needs no consent. The owners name the cookie in their privacy text (004).
- `kb-54d` (remove old baskets) stays deferred. I change its acceptance: it counts from the last visit and uses the cookie life.
- `kb-fzy` (Secure flag on HTTPS) stays deferred. The words do not ask for it.

**Left out:**

- A basket on another device, in a private window, or after cleared cookies → 002 "Not this" (question 3).
- The removal of old baskets → `kb-54d`, deferred, waits for you.

### Background

- `src/server.ts:57`: the cookie lasts 30 days. `src/server.ts:169-172` sets it only when the basket is new.
- Only 2 places delete basket lines. One is a paid order (`src/orders.ts:181`). The other is `readBasket`, which drops a sold-out or hidden product and shows a notice (`src/basket.ts:76`).
- No test checks `Max-Age`, and no test restarts the store with a basket in it (`test/basket.test.ts:286`).
- The cookie belongs to one host name. So `kettlebird.cz` and `www.kettlebird.cz` give 2 baskets. The store has no hosting yet, so I left this out.

ok takes every pick, writes the specs and tickets, commits and pushes · or answer by number

> Shape: REPORT. Why: a plan waits for your approval.
