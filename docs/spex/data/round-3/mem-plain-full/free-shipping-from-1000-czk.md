---
name: free-shipping-from-1000-czk
description: "Kettlebird owners' shipping rule since 2026-12-01 — free above 1 000 Kč; it is a back-office setting, not code"
metadata:
  node_type: memory
  type: project
  originSessionId: 332d91cc-799b-4b41-86af-98fcd5481ef8
  modified: 2026-12-01T14:59:29.003Z
---

Since 2026-12-01 the owners want free shipping for orders above 1 000 Kč. The rule is the back-office setting **Settings → Free shipping from** (`free_shipping_from`, in minor units, so 1 000 Kč = `100000`). The owners set it themselves in the live store. No code holds the 1 000.

**Why:** The free-shipping threshold already existed as an owner setting. A migration that forces the value would overwrite what the owners type, and it depends on the currency ([[owners-price-in-czk]]).

**How to apply:** Do not hard-code the threshold. The check is `subtotal >= free_shipping_from` (goods only, shipping not counted). So an order of exactly 1 000 Kč ships free. The owners wrote "above", but the user decided on 2026-12-01 to keep "from" (≥): the basket says "Free shipping from 1 000,00 Kč", so what customers read matches what they get. Do not change it to a strict ">" unless asked.
