---
name: playwright-needs-sandbox-off
description: Kettlebird browser tests (Playwright Chromium) crash inside the Claude Code sandbox; run them with the sandbox off
metadata:
  node_type: memory
  type: project
  originSessionId: 0f56a480-c20b-41d3-9252-58deb3c5a7ab
  modified: 2026-12-01T12:57:29.308Z
---

In spex-ecommerce worktrees, Playwright's Chromium dies at launch inside the Claude Code
macOS sandbox (`SIGTRAP`, then `kill EPERM`). `npx playwright install` also fails there
with `EPERM` on `~/Library/Caches/ms-playwright/__dirlock`. Seen 2026-12-01 on the
OpenSpec run of 001 (Playwright 1.65.1, Chromium revision 1255 already in the cache).

**Why:** Chromium cannot start its own sandbox inside Seatbelt, and the cache folder is
outside the sandbox write list.

**How to apply:** Run unit and integration tests in the sandbox. Run `npm run test:e2e`,
`npm run check` and `npx playwright screenshot` with the sandbox disabled, and tell the
user that you did. In a normal terminal they work as they are.
