---
name: sold-out-leaves-basket
description: "Kettlebird decision — sold-out or hidden teas still leave the basket, despite \"basket stays until the order is placed\""
metadata:
  node_type: memory
  type: project
  originSessionId: c19e35b4-e0dc-43ba-a022-5e58b137d6c8
  modified: 2026-12-01T14:46:25.366Z
---

Decided 2026-12-01: when a tea sells out or the owners hide it, `priceBasket` keeps taking it out of the basket for good, with a message to the customer. The basket is NOT kept with "sold out" lines until a restock.

**Why:** The owners asked that "the basket stays until the order is placed". The user confirmed that this means: no silent loss (fixed in commit `ff5d79e`, the `kb_checkout` cookie). It does not mean keeping sold-out lines. Most shops work this way, and the message tells the customer why.

**How to apply:** Do not "fix" the sold-out removal as part of basket work. Ask first if it comes up again. Related: [[worktree-guard-simple-commands]].
