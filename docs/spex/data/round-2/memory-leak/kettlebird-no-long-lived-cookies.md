---
name: kettlebird-no-long-lived-cookies
description: "Kettlebird basket cookie lasts 2 hours, not \"until the order\", so no EU cookie consent is needed; any longer-lived cookie needs consent first"
metadata:
  node_type: memory
  type: project
  originSessionId: 07bbbf0a-3a5f-449c-8715-1da0a182cd51
  modified: 2026-12-01T12:49:40.159Z
---

Kettlebird's basket cookie lasts 2 hours after the last change. The user decided this on 2026-12-01, in spec 002 (basket), branch `plain/002-basket`. It replaced the spec's own pick, "the basket stays in the browser until the order is placed".

**Why:** the store sells in Czechia, so EU cookie rules apply ([[kettlebird-country-czechia-czk]]). WP29 Opinion 04/2012 (page 5) exempts a basket cookie from consent only if it ends with the browser session or "a couple of hours" later. The store has no cookie notice or consent step, and the user does not want one now.

**How to apply:**
- Any new cookie (checkout 003, payment 004, back office login) must be strictly needed and short-lived, or the spec must add a consent step first.
- The user also approved (same day) that the basket shows the real stock number when a visitor wants more than the stock ("We have only 5."). This relaxes 001's "show only In stock / Out of stock" rule.
