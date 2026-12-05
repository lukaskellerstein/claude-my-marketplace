# spex: the measurements

Is a spec-driven tool worth its cost against plain Claude Code? This folder holds what we
measured to answer that, on one small project, on 2026-12-01 and 2026-12-02. The plugin
itself is in [`plugins/spex/`](../../plugins/spex/).

## The rule

> A tool must be cheaper and faster at the same quality, or far better at more cost.

A run counts only when the tool got the whole idea, planned it its own way, and took it to
the end. Runs on slices of someone else's plan, and runs that stopped halfway, are kept as a
record but not compared.

## The answer so far

Three tools took the whole store to the end:

| | Plain Claude Code | Beads | spex 4.0 |
|:--|:--|:--|:--|
| Cost | 14.22 USD | 36.61 USD | 38.67 USD |
| Time | 40 min | 95 min | 98 min |
| Blind review, of 25 | 19 | 22 | 24 |

- Quality rose with the plan, and so did the cost: 2.6 to 2.7 times plain.
- Most of plain's gap was missing owner decisions. With seven decisions written into its
  prompt, plain scored 25 of 25 for 19.96 USD. Against that run, spex 4.0 scored higher on
  Code Judge (80.3 against 70.8), but at about twice the cost, so it does not pass the rule.
- BMAD's full method started the whole store and did not finish (about 95 USD, 1 of 6 epics).
- spec-kit, OpenSpec, Superpowers and GSD Core never ran on the whole idea: no comparable
  result yet.
- Not measured yet: a project too big for a few sessions.

## Where to read on

| File | What it holds |
|:--|:--|
| [`results.md`](results.md) | the rule for a comparison, the method, every number, the findings, and the record of the slice runs |
| [`data/`](data/) | the raw records: briefs, logs, one JSON per headless call, blind reviews, Code Judge scorecards |
| [`tools/`](tools/) | the scripts that took the measurements |

## The tools in `tools/`

| Script | What it does |
|:--|:--|
| `spexrun.sh` | runs one headless Claude Code session in a worktree of the test repo and saves its JSON; `BUDGET` caps the cost of one call |
| `cost.py` | tokens, subagents, time and cost of sessions, from their transcripts |
| `calls.py` | what the agents of a session did, call by call |
| `export_reports.py` | the brief and the final report of every subagent of a session, one Markdown file each |
