---
name: gsd-commits-by-hand
description: "In GSD flows, the auto-mode check blocks the GSD commit helper; the user commits planning files by hand"
metadata:
  node_type: memory
  type: feedback
  originSessionId: 441b953a-61c9-4e99-8332-6c6b56ddee8e
  modified: 2026-12-01T12:49:07.996Z
---

In GSD workflows here, do not call `gsd-tools.cjs query commit`. Write the files, tell agents not to commit, and give the user the list of commit commands at the end. The user chose this on 2026-12-01 (gsd/001-store-catalog, /gsd-new-project).

**Why:** The auto-mode classifier blocked `node .claude/gsd-core/bin/gsd-tools.cjs query commit ...` twice as an "unwanted action", even after the user approved GSD commits. This is likely because of the global "never commit" rule. Plain `git commit` would get around the same check, so do not use it. The user can unblock it with an allow rule in `.claude/settings.local.json`: `Bash(node .claude/gsd-core/bin/gsd-tools.cjs query commit:*)`.

**How to apply:** At the start of a GSD flow, ask once if the allow rule is in place. If it is not, skip every commit step and list the commits at the end. The gsd-research-synthesizer commits by default, so tell it to skip its commit step. Related: [[kettlebird-country-czechia-czk]].
