---
depends_on: [001-store-catalog, 002-basket, 003-checkout, 004-online-payment]
source: ["IDEA.md#what-we-want"]
---
# 009 Tea sizes store

> A note: /spex:plan writes the full spec when the turn of this spec comes. Until then it holds the boundary and what you gave, nothing more.

## Why

- The shop wants to sell each tea in more than one amount.
- Each amount has its own price and its own stock.
- Your text puts it after the store works, so it comes after 008.

## What

- Each tea is on sale in three sizes: 50 g, 100 g and 250 g.
- Each size shows its own price, and if it is in stock.
- The visitor picks a size, and the basket and the order keep it. Teapots and cups have no sizes.

## Not this

- The owners do not set the size prices and stock here: 010.
- No sizes other than the three.
- No sizes for teapots and cups.

## From your idea

- Later: sizes ← IDEA.md#L19
- When the store works, we want to sell each tea in three sizes: 50 g, 100 g and 250 g ← IDEA.md#L19-L20
- Each size has its own price and its own stock ← IDEA.md#L20
- Teapots and cups have no sizes ← IDEA.md#L21

## Open questions

- 🟧 medium · How do the teas that exist get their three sizes? Pick: a one-time change that puts each tea's old price and stock on its 100 g size, and gives 50 g and 250 g a price and a stock from the seed file of 001, so all three sizes can be bought before 010 lets the owners set them.
- 🟧 medium · Does a paid order lower the stock of the size it holds? Pick: yes, at payment, as the 004 pick does for a whole tea, because each size has its own stock (L20). This changes the stock rule of 004-online-payment.
- 🟨 small · Which size does the page pick first? Pick: 100 g.
