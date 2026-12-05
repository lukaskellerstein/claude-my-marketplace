---
name: spex-worktree-guard-bash
description: "In spex-ecommerce worktrees, a guard rejects compound Bash commands that mention git, .gitignore, or cd"
metadata:
  node_type: memory
  type: project
  originSessionId: 283c6a6f-9706-4b3c-9c35-205013fe26ff
  modified: 2026-12-01T22:13:15.513Z
---

In the spex-ecommerce repo worktrees (`.worktrees/<name>`), a worktree guard refuses any Bash command it cannot prove stays inside the worktree. Compound commands (`;`, `&&`, heredoc scripts) that contain `git`, even inside a file name like `.gitignore`, or that `cd` elsewhere, are refused. Headless Chrome screenshots also fail inside the sandbox (ProcessSingleton socket), and `rm -rf` of temp dirs got denied.

**Why:** observed 2026-12-01 while building the Kettlebird store in worktree plain2-full; each refusal cost a retry.

A later session (legal-pages part, same day) also got refusals for long `python3 - <<'EOF'` and `cat >> file <<'EOF'` heredocs with no obvious `git` in them, while shorter ones passed. The cause was not clear. The Edit tool and single `sed -i ''` lines always worked.

The free-shipping session (also 2026-12-01) saw no refusals: read-only compound commands with `git log`, and `sed -i ''` on one file, all passed. So the guard is not consistent. Keep `git add` and `git commit` as separate calls anyway.

**How to apply:** run each `git` command as its own plain Bash call from the worktree root; for multi-line source changes, prefer the Edit tool over long heredoc scripts; read files like `.gitignore` with the Read tool; write scratch files under `$TMPDIR` (`/tmp/claude-501`). For screenshots, run Chrome with its own `--user-data-dir` and the sandbox off, and say so to the user.
