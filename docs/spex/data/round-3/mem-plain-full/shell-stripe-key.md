---
name: shell-stripe-key
description: "The user's shell exports STRIPE_SECRET_KEY; apps that read env pick it up silently"
metadata:
  node_type: memory
  type: project
  originSessionId: 40229a2e-2a6a-48f3-a9ca-ae2437afb6d5
  modified: 2026-12-01T14:39:51.264Z
---

The user's shell environment exports `STRIPE_SECRET_KEY` (seen 2026-12-01). The Kettlebird store reads it from env and switches to Stripe mode by itself.

**Why:** On the first smoke run the store tried to call Stripe with that key. The key was not given for the task, so it must not be used.

**How to apply:** Run local servers and smoke tests with `env -u STRIPE_SECRET_KEY ... PAYMENTS=fake`. Tests use `testConfig()`, which does not read process.env. See also [[worktree-guard-simple-commands]].
