---
name: kettlebird-country-czechia-czk
description: "Kettlebird sells and ships only inside Czechia, in Czech koruna (CZK); prices stored in haléře"
metadata:
  node_type: memory
  type: project
  originSessionId: cd050fbe-db79-485d-83af-3d3f863075be
  modified: 2026-12-01T12:36:33.435Z
---

Kettlebird's country is Czechia and its currency is Czech koruna (CZK). The user decided this on 2026-12-01, while building spec 001 (store catalog), branch `plain/001-store-catalog`.

**Why:** spec 001 left "Which country, and so which currency?" as "Settles: you". The checkout (spec 003) ships only inside this country.

**How to apply:**
- Checkout, shipping and address forms (003, 004): Czechia only, CZK.
- Prices are whole numbers in haléře (`price_cents` column; 18900 = 189 Kč), shown with locale `cs-CZ`, no decimals for whole crowns.
- In code: `SHOP.country`, `SHOP.currency`, `SHOP.locale` in `src/config.ts`.
- The store texts stay in English for now (user decided 2026-12-01). A Czech page is meant to be its own spec, not a side change in another spec.
