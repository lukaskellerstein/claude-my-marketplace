---
name: kettlebird-checkout-decisions
description: "Kettlebird checkout (003): flat 99 Kč shipping per order; a saved order takes stock before payment, so 004 must give it back"
metadata:
  node_type: memory
  type: project
  originSessionId: 909bdbf5-9059-4480-b34d-5ebee98d3e2b
  modified: 2026-12-01T13:00:18.412Z
---

The user took these picks on 2026-12-01, in spec 003 (checkout), branch `plain/003-checkout`.

- Shipping is one flat charge for each order: 99 Kč "for now". It is `SHOP.shippingCents` in `src/config.ts`. A saved order keeps its own charge.
- A saved order takes its products from the stock at once, before any payment. Without this, two visitors could both order the last teapot.

**Why:** IDEA.md says the owners do not know what to charge for shipping, so 99 Kč is a working amount that they can change. The stock rule was not in the spec. The user approved it when asked.

**How to apply:**
- Payment (004) must put the stock back for an order that fails payment or is never paid.
- Payment (004) must also rename the "Place order" button. EU Consumer Rights Directive Art. 8(2) needs a label that says the order costs money, for example "Order and pay".
- Do not treat 99 Kč as final. Ask before you build free shipping or a charge that depends on weight.
- Related: [[kettlebird-country-czechia-czk]], [[kettlebird-no-long-lived-cookies]].
