---
depends_on: [001-store-catalog]
source: ["IDEA.md#what-we-want"]
---
# 002 Basket

> A note: /spex:plan writes the full spec when the turn of this spec comes. Until then it holds the boundary and what you gave, nothing more.

## Why

- A customer often wants more than one tea in one order.
- Today they list the teas in an email or on the phone.
- The checkout (003) needs a basket to take its teas from.

## What

- A visitor puts teas in a basket.
- The visitor sees what is in the basket.

## Not this

- No checkout and no payment: 003 and 004.
- No account: the store has none.
- No sizes: 009.

## From your idea

- People put teas in a basket ← IDEA.md#L11

## Open questions

- 🟧 medium · Can a visitor put a tea that is not in stock in the basket? Pick: no, because the shop cannot ship it.
- 🟧 medium · Can a visitor change the amount, or take a tea out of the basket? Pick: yes, both, because without them a wrong click costs a new order.
- 🟨 small · Do teapots and cups go in the basket too? Pick: yes, because you sell them (L3-L4).
- 🟨 small · Does the basket show a total? Pick: yes, the sum of the items; shipping comes in 003.
- 🟨 small · How long does a basket stay, with no account? Pick: in the visitor's browser until the order is placed.
