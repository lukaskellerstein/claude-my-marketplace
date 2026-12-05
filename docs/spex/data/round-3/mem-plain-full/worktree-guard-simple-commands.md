---
name: worktree-guard-simple-commands
description: The spex-ecommerce worktree guard refuses long or chained Bash commands; keep each command plain
metadata:
  node_type: memory
  type: feedback
  originSessionId: 40229a2e-2a6a-48f3-a9ca-ae2437afb6d5
  modified: 2026-12-01T14:39:54.973Z
---

In the spex-ecommerce worktrees, the session guard hook refuses Bash commands it cannot verify: `cd $TMPDIR && ...`, multi-line curl chains with variables, python heredocs with backticks, and `printf >> file; npm ...` chains.

**Why:** The guard must prove that every command stays inside the worktree; complex commands fail that check.

**How to apply:** One plain command per Bash call. Use Edit/Write for file changes. Put multi-step smoke flows into a test file instead of curl chains. Related: [[shell-stripe-key]].
