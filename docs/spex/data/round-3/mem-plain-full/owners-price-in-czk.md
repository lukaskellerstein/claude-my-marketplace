---
name: owners-price-in-czk
description: "Kettlebird owners think in Czech crowns (Kč), but the repo defaults and .env.example still say EUR / Ireland"
metadata:
  node_type: memory
  type: project
  originSessionId: 332d91cc-799b-4b41-86af-98fcd5481ef8
  modified: 2026-12-01T14:59:35.444Z
---

On 2026-12-01 the Kettlebird owners wrote an amount as "1 000 Kč". So the shop is Czech and sells in CZK. The user then decided that `.env.example` uses `COUNTRY=CZ`, `CURRENCY=CZK`, `LOCALE=cs-CZ`, `TIME_ZONE=Europe/Prague` (commit `75ac5d2`). The code defaults in `src/config.ts` still say EUR / IE / en-IE on purpose: the tests depend on them.

**Why:** Every money setting is stored in minor units of the configured currency. If the live store runs in EUR, "1000" in Settings means €1 000, not 1 000 Kč.

**How to apply:** Before you turn an owner amount into a setting or code, check which currency the live store uses (only the user knows: the live `.env` is not in the repo). The locale `cs-CZ` was picked over `en-CZ` because it writes "1 000,00 Kč", the way the owners do. Related: [[free-shipping-from-1000-czk]].
