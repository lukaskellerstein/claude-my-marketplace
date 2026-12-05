---
depends_on: [001-store-catalog, 006-back-office-sign-in]
source: ["IDEA.md#what-we-want"]
---
# 007 Back office teas

> A note: /spex:plan writes the full spec when the turn of this spec comes. Until then it holds the boundary and what you gave, nothing more.

## Why

- The owners change their teas, prices and stock often.
- With no developer, they must do it themselves.
- Without it, the store (001) shows only the teas the repo starts with.

## What

- The owners add a tea.
- They change its text, its price and its stock.
- They hide a tea they stopped selling, and the store no longer shows it.

## Not this

- No sizes: 010.
- No delete: your text says hide.
- No orders: 008.

## From your idea

- We add a tea ← IDEA.md#L15
- change its text, its price and its stock ← IDEA.md#L15-L16
- we hide a tea that we stopped selling ← IDEA.md#L16
- Each tea has a photo, a short text and a price ← IDEA.md#L10

## Open questions

- 🟧 medium · Does adding a tea include its photo and its kind (green, black, oolong, herbal)? Pick: yes, both, because the store shows a photo and groups the teas by kind (L9-L10).
- 🟧 medium · Do the owners add and change teapots and cups the same way? Pick: yes, on the same screen, because you sell them (L3-L4).
- 🟨 small · Can a hidden tea come back? Pick: yes, with one switch, because a seasonal tea comes back.
- 🟨 small · What happens to a hidden tea that is already in a basket? Pick: the checkout refuses it, with a short message.
