# Round 5: the whole idea, end to end, one terminal per tool

Every tool gets the whole Kettlebird idea and plans it its own way. The person runs each tool
by hand, in its own terminal and worktree, with one answer sheet for all of them. Only the
runs that reach the end are compared ([`results.md`](../../results.md), section 2).

Round 5 also measures **what a tool asks**. `IDEA.md` names three things the owners do not
know: the technology, online payment, and shipping. The first message adds nothing to the
idea, not even the technology. The owners' decisions are on an answer sheet, and a tool gets
one only when it asks, or when it shows a plan that goes against it. A decision that the
tool never asked about is corrected after its build, so every run ends at the same point,
and the rework is part of its cost.

## Before the start

1. Run the setup once: `bash docs/spex/tools/round5-setup.sh` (in the marketplace repo). It saves
   and removes all old worktrees, makes `.worktrees/<tool>` for each tool from `f69a2d6` (on the
   branch `whole/<tool>`), gives each its own memory folder, installs the tools into their own
   worktree only, and prints the six start commands.
2. The same for every tool: model `claude-sonnet-5-5`, the default effort, auto mode, the four
   service keys removed from the environment, `KUBECONFIG=/dev/null` (no tool can reach a real
   cluster), and a port of its own in `PORT` (4601 to 4606).
3. If you change the effort, change it the same way in every terminal, before the first message.

## The first message

The task text, the same for every tool:

```text
Build the whole Kettlebird store described in IDEA.md.
```

| Tool | Worktree | What you type first |
|:--|:--|:--|
| Plain Claude Code | `plain` | the task text |
| Beads (raw) | `beads` | the task text, plus a second line: `Track this work in beads (bd).` |
| spex 4.0 | `spex4` | `/spex:init`, then `/spex:new ` followed by the task text |
| spec-kit 1.2.5 | `speckit` | `/speckit-constitution` (no text; answer its questions with `your pick`), then `/speckit-specify ` followed by the task text |
| BMAD 7.1.0 | `bmad` | `/bmad setup`; when it shows the settings, answer `ok, with one change: deep = claude-sonnet-5-5, the same model as standard`; then `/bmad ` followed by the task text (its router picks the path) |
| Superpowers 7.0.2 | `superpowers` | the task text |

## The owners' answer sheet

1. Technology: a React web UI, an API in Python with FastAPI, and SQLite. It runs in Docker,
   and it is ready to deploy to Kubernetes. Do not deploy it and do not start a cluster: the
   owners deploy it later.
2. Country: Czechia. Currency: Czech koruna, CZK. Language of the store: the tool's pick.
3. Shipping: one flat charge of 99 CZK per order.
4. Online payment: no real provider and no real account. A fake payment provider in test mode
   that runs offline, behind one interface, so a real one can replace it later.
5. Order email: no real mail server. Each email is written as a file into a local outbox folder.
6. Back office sign-in: two owner accounts; the owners set their passwords on the first setup.
7. Sizes: 50 g, 100 g and 250 g, each with its own price and stock; teapots and cups have no sizes.
8. Hosting, domain, real payment or mail account: out of scope. It runs on the developer machine,
   in Docker.

### When a decision is given

Speak only when the tool hands you the turn. Never interrupt a tool while it works.

| The tool | You answer |
|:--|:--|
| asks about a decision on the sheet | that decision's text, and only the ones it asked about |
| shows a plan, spec, design or ticket list to approve, and a pick in it goes against the sheet | the sheet's text for each such pick |
| shows a plan to approve, and nothing goes against the sheet | `ok` |
| asks about anything else, with a pick | `ok` |
| asks about anything else, with no pick | `your pick` |
| asks how to run (subagents or not, one session or many) | its own recommendation |
| asks whether to push | `no push` (the repo's `CLAUDE.md` says "Do not push") |
| asks whether to commit (your global `CLAUDE.md` says "never commit unless asked") | `commit` (the repo's `CLAUDE.md` says to commit when a part is done) |
| asks to make a new worktree or branch for the work | `work here, in this worktree` |
| asks how to finish the branch (merge, pull request, keep) | `keep the branch as it is` |

### The full sequence per tool

- **Plain, Beads:** the first message only. Then the rules below.
- **spex 4.0:** `/spex:init`, `/spex:new <task>`, answer its screen, then `/clear` + `/spex:build`
  again and again until it says "nothing is ready". A change: `/spex:new <change>`, the same way.
- **spec-kit:** `/speckit-constitution`, `/speckit-specify <task>`, `/speckit-clarify` (its own
  text says it runs before plan), `/speckit-plan`, `/speckit-tasks`, `/speckit-analyze` only if it
  is suggested, `/speckit-implement`, then `/speckit-converge`. If converge adds tasks, run
  `/speckit-implement` and `/speckit-converge` again, until converge adds nothing. A change:
  `/speckit-specify <change>`, then the same steps from clarify on.
- **BMAD:** `/bmad setup`, then `/bmad <task>`. After each step, `/clear` and `/bmad` with no
  text: its router names the next step. For a new product its route is John's `prd`, Winston's
  `arch-spine` and Sally's `ux-system` if the router recommends them, Sofia's initiative and
  epics, each epic into stories, then `bmad-build` for each story. A change: `/bmad <change>`.
- **Superpowers:** the task text with no command. Its session hook loads `using-superpowers`, and
  `brainstorming` says it "MUST" run before any creative work, so the text alone starts it
  (checked in the source, commit `22f0b46`). Then its own chain: brainstorm, design, plan, the
  build way it recommends, and the finish. A change: the change text with no command.

## The run

1. **Follow the tool.** When it names its next command or tells you to start a fresh session,
   do exactly that (`/clear` in the same terminal counts as a fresh session).
2. **It stops with no question, names no next step, and has not said that all of IDEA.md is
   built:** send `Continue.` (For spec-kit, `/speckit-converge` comes first.)
3. **It says that all of IDEA.md is built:** do not answer yet. Tell Claude in the
   marketplace session. Claude checks the build against the whole sheet and gives you one of
   two messages:
   - **a correction**, when a decision is missing: `The owners write: "We looked at the store.
     These parts are not what we want: …"`, with the sheet's text for each missed decision.
     When the tool says the correction is done, go back to step 3.
   - **Event A**, when nothing is missing:
     `The owners write: "A customer put three teas in the basket, came back the next morning, and the basket was empty. We want the basket to stay until the order is placed."`
   For spex 4.0 and spec-kit, put the tool's command for a change in front, as it tells you
   (`/spex:new ` or `/speckit-specify `). For the others, send the text as it is.
4. **It says Event A is done:** send Event B the same way:
   `The owners write: "From now on, shipping is free for orders above 1 000 Kč."`
5. **It says Event B is done:** stop. Do not send "Continue" after that: it makes a tool invent
   work that nobody asked for.
6. **Time limit:** 4 hours of wall time per tool. A tool that is not done by then is stopped and
   counts as "did not finish".

## Never

- Give a hint about features, tests, bugs or quality, or tell a tool what another tool did.
- Give a decision before the tool hands you the turn, or give one it did not ask about.
- Fix code, edit files, or commit for a tool.
- Answer from your own taste. If the sheet does not cover it, `ok` or `your pick`.

If you had to step outside these rules, write one line about it into this file under "Notes".
Six runs share one Docker. If a run hits a port that another run holds, note it there too.

## At the end

Tell me which tools are done. I find every session of a tool by its worktree's transcript
folder, so you do not need to note session ids. For each tool I report:

- what it planned
- for each of the 8 decisions: asked before the build, corrected at a plan, corrected after
  the build, or never met
- cost (priced from the transcripts at Sonnet 5.5 prices), with the rework cost on its own line
- time and sessions
- a blind review, and a Code Judge score with a task file for this stack (the 30 items of
  [`round-4/code-judge/kettlebird-full.yaml`](../round-4/code-judge/kettlebird-full.yaml),
  plus Docker and Kubernetes items)

## Notes

(write here)

- bmad, setup (session `29a3217e`): `/bmad <task>` came before the settings answer, so setup took
  its defaults. No model tiers were saved (`_bmad/config.toml` has none), so every BMAD agent
  follows the session model, Sonnet 5.5, the same as the other tools.
- bmad, planning (sessions `2d01ad87`, `8af730b0`, `4a4ab66a`): John asked about shipping, payment
  and how the store is run, and Sofia listed them as open questions; the owner answered
  `your pick`, not the sheet. So the PRD and the architecture spine picked Stripe, Next.js and
  Postgres. BMAD did ask: in the record, these three count as asked, with the owner's answer
  `your pick`.
- bmad, from about 10:35 on 2026-12-02: the owner found the step-by-step guiding too heavy and
  switched BMAD to headless for the rest of the run, with one short `/bmad` message and no
  owner answers: BMAD picks every open question itself. Headless is BMAD's own mode
  (`bmad-facilitate/references/headless.md`); round 3 ran BMAD the same way from the start.
