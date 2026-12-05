NEW · change to 002 and 004

The owners' rule changes two closed specs: 002 (basket and checkout) and 004 (settings). I add 3 tasks and reopen both epics. I have not written anything yet.

**002 Basket and checkout** (`kb-n11`, reopen)
- What: "a flat shipping charge" → "a shipping charge, free above a limit".
- A3, added: "Shipping is free when the subtotal is more than the free-shipping limit. The limit is a setting with the start value 1 000 Kč."
- A17, new: basket and checkout show the rule: "Doprava zdarma pro objednávky nad 1 000 Kč", with the limit from the settings.
- New task, P1: **Free shipping for orders above the limit.** It adds the setting to new and running stores. Basket, checkout, the saved order, the payment amount and the mail all use it.
- New task, P2: **Basket and checkout name the free-shipping rule.** Needs the P1 task.

**004 Back office orders** (`kb-12c`, reopen)
- A4, added: the free-shipping limit, in whole koruny. An empty field means no free shipping.
- New task, P2: **Settings page: the free-shipping limit, and the README.** Needs the P1 task.

No ticket closes. No deferred `later` ticket matches these words.

**My picks** (they go into the Decisions of 002)
- Only the goods count toward 1 000 Kč (the subtotal). Shipping does not count.
- The upgrade turns the rule on at once, at 1 000 Kč, also on the running store ("From now on").
- Paid orders keep the shipping charge they saved. So do pending orders made before the upgrade.
- A free shipping line shows `0 Kč`, as it does now with a charge of 0.
- No "add 120 Kč more for free shipping" hint: that is not in the words. It goes under "Not this" in 002.

---

## 🔴 QUESTIONS

────────────────────────────────────────

### 1 · Does an order of exactly 1 000 Kč still pay shipping?

**Context:** "Above 1 000 Kč" means more than 1 000 Kč. Some Czech shops write "nad 1 000 Kč" and mean "1 000 Kč or more". Your answer becomes a test: 1 000 Kč pays 99 Kč, or it ships free.

**My pick:** yes, it pays. Free shipping starts at 1 001 Kč. This matches the owners' words and the text the basket shows.

────────────────────────────────────────

### 2 · Do the owners change the 1 000 Kč limit themselves, in Nastavení?

**Context:** The shipping charge is already a setting (004 D4), so the owners change it with no developer. A limit fixed in the code saves one task, but then every change needs a developer.

**My pick:** yes, a setting. It starts at 1 000 Kč. An empty field turns free shipping off.

────────────────────────────────────────

ok takes every pick, writes the specs and tickets, commits and pushes · or answer by number

---

## 🟡 WARNINGS

- **I will commit, but I will not push.** The repo `CLAUDE.md` says "Do not push", and branch `spex4-full` has no upstream, so `git push` fails. I will also skip `bd dolt push`. If you do want a push, say so with your answer.
- **Spec 005 (tea sizes) has to wait.** Epic `kb-654` needs `kb-12c`. When I reopen `kb-12c`, its task `kb-65f` stops being ready until the 3 new tasks are built. They touch the same totals code, so I recommend building them first.

> Shape: REPORT. Why: a plan waits for your approval.
