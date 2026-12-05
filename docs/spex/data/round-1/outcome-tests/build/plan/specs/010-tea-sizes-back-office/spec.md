---
depends_on: [007-back-office-teas, 008-back-office-orders, 009-tea-sizes-store]
source: ["IDEA.md#what-we-want"]
---
# 010 Tea sizes back office

> A note: /spex:plan writes the full spec when the turn of this spec comes. Until then it holds the boundary and what you gave, nothing more.

## Why

- Each size has its own price and stock, and only the owners know them.
- After 009, a size price can change only in the data.
- The owners must also pack the right size.

## What

- The owners set the price and the stock of each size of a tea.
- The owners see the size of each tea on an order.
- Teapots and cups keep one price and one stock.

## Not this

- No sizes other than 50 g, 100 g and 250 g.
- No sizes for teapots and cups.
- No new store pages: 009 shows the sizes.

## From your idea

- three sizes: 50 g, 100 g and 250 g ← IDEA.md#L19-L20
- Each size has its own price and its own stock ← IDEA.md#L20
- Teapots and cups have no sizes ← IDEA.md#L21
- change its text, its price and its stock ← IDEA.md#L15-L16

## Open questions

- 🟨 small · Can the owners hide one size and keep the others? Pick: no, because the text names three fixed sizes; a size with no stock shows as out of stock.
