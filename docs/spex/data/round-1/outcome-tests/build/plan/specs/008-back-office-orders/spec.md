---
depends_on: [003-checkout, 004-online-payment, 006-back-office-sign-in]
source: ["IDEA.md#what-we-want"]
---
# 008 Back office orders

> A note: /spex:plan writes the full spec when the turn of this spec comes. Until then it holds the boundary and what you gave, nothing more.

## Why

- Today every order goes into a notebook.
- The owners need one list of what to pack, and what is gone.
- Without it, an order in the store reaches nobody.

## What

- The owners see the new orders: what was ordered, and where it goes.
- They mark an order as shipped.

## Not this

- No shipping labels and no tracking: your text does not ask for them.
- No email to the customer when shipped: your text does not ask for it.
- No refunds.

## From your idea

- We see the new orders ← IDEA.md#L16-L17
- we mark an order as shipped ← IDEA.md#L17

## Open questions

- 🟧 medium · Is a new order every saved order, or only a paid one (004)? Pick: only a paid one, because the owners ship only what is paid.
- 🟨 small · Can the owners see the shipped orders too? Pick: yes, in a second list, so the notebook is no longer needed.
- 🟨 small · Can "shipped" be taken back? Pick: yes, for a wrong click.
