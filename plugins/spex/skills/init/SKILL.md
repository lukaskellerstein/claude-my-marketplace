---
name: init
description: Set up spex in this repo, once. Checks for bd (Beads) and b9s, runs bd init, and adds the spex rules to CLAUDE.md.
disable-model-invocation: true
allowed-tools: Bash(bd *), Bash(command -v *), Bash(git rev-parse *), Bash(git remote *), Bash(git status*), Bash(mkdir -p specs), Read, Edit, Write
---

# spex init

Run the steps in order, from the top folder of the repo. Stop at the first step that
fails, and say what the person must do.

1. **bd.** Run `bd version`. If it is missing, stop and print the install line:
   `brew install beads` (or `npm install -g @beads/bd`). spex needs bd 1.3 or later.
2. **Git.** `git rev-parse --show-toplevel`. Not a git repo: stop. spex keeps the specs in git.
3. **Beads.** If `bd where` finds a database, keep it as it is. If not, and this folder is
   a linked git worktree (`git rev-parse --git-dir` is not the same as
   `git rev-parse --git-common-dir`), stop: run `/spex:init` in the main checkout. All its
   worktrees share that one database, and a `bd init` here makes a second one that no other
   checkout sees. Else run `bd init --non-interactive`. Tell the person what bd init does:
   - it names the tickets after the folder (`<folder>-a1b2`),
   - it connects the tickets to `origin` when the repo has one,
   - it writes `AGENTS.md`, a Beads block in `CLAUDE.md`, and a start hook that runs `bd prime`,
   - it commits its own files, in one commit.
4. **Remote.** `git remote get-url origin`. With a remote: the tickets travel with
   `bd dolt push` and `bd dolt pull`, on the ref `refs/dolt/data` of that remote, not in a
   branch. A new clone runs `bd bootstrap` once. With no remote: the tickets stay on this
   machine. Tell the person: everyone who can read the remote can read the tickets, with
   the words they quote. On a public repo, they are public.
5. **The spex block.** Add the block below to the end of `CLAUDE.md`. If a block between
   the same two markers is already there, replace it.
6. **Board.** `command -v b9s`. Missing: print `brew install vanderheijden86/tap/b9s`. It is
   optional. It shows the tickets as a board, one lane per epic (`b9s`, or `b9s web` for a
   browser).
7. **Specs folder.** `mkdir -p specs`.

```markdown
<!-- BEGIN SPEX -->
## spex

This repo uses spex on top of Beads.

- A spec is a file `specs/NNN-name.md`. Each spec is one Beads epic. Every ticket of the
  spec has `spec_id` set to the file path: `bd list --spec specs/NNN` lists them.
- The spec file says what must be true, and why. The tickets say what is left to do.
- To change what a spec says: change the spec file first (What, Acceptance, and a dated
  line under Changes), then the tickets.
- The person's own words stay word for word, under "Your words". Never edit them.
- Build tickets only through `/spex:build`, which the person types. It commits once for
  each ticket: typing it is the request to commit, also where the Beads block above says
  "do not commit unless asked". It pushes only after the person's ok.
- While a build is not finished, `specs/CHANGES.md` lists what it made differently from
  the plan, one line each. Read it before you build or plan. When nothing is left to
  build, `/spex:build` moves the lines into the specs and deletes the file.
- Work found outside a spec's Acceptance gets the label `later` and is deferred. It waits
  for the person: `bd list --status deferred -l later`.
- Tests and runs never use real keys or real accounts of outside services.
- The board: `b9s`, or `b9s web`.
<!-- END SPEX -->
```

## Reply

- First line: `INIT · done`, or `INIT · stopped at step N`.
- One line for each step: what you found or did.
- If `CLAUDE.md` changed, the last line is: `ok commits CLAUDE.md · NEXT /spex:new <your idea>`.
  Commit only after the ok: `git add CLAUDE.md && git commit -m "spex: init"`.
- Else the last line is: `NEXT /spex:new <your idea, in your words>`.
