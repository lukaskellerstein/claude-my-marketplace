# code-judge

Scores a project from 0 to 100, from five angles. A script measures everything a script can
measure. Agents judge only what needs judgment, on a blind copy, with a fixed rubric, and
every point they take away names a file and a line that the script checks.

| Angle | Question | Measured by |
|:--|:--|:--|
| **Works** | Does the product do the job, run, and hold no real defect? | a script runs it; agents find defects and a second agent must show each one |
| **Code** | Does the code hold the five values: clean, SOLID, easy to read, simple, follows the defined technologies? | three judges; metrics can cap a level |
| **Tests** | Do the project's tests notice when the code breaks? | a script applies 10 small breaks and runs the tests |
| **Docs** | Can a new person trust the docs and the history? | a script runs the commands of the docs; one judge reads the rest |
| **Ship** | Can the product run on another machine? | a script builds the image and checks the definitions |

Languages: JavaScript, TypeScript, Python and Go. Any other language gets size, complexity
and copied code only, and the scorecard says what was skipped.

## The commands

| Command | What it does |
|:--|:--|
| `/code-judge:score [path]` | Judges the project in a folder as it is. All five angles count |
| `/code-judge:score --task <file> --result <file>` | Judges one result of a benchmark task. It also checks what the task asked. Docs and Ship show, and they count only when the task file asks |
| `/code-judge:defects --out <run>` | Runs only the defects part of a finished run again: the reviewers, the reproducers and the merger. Every other result stays, so it takes minutes, not an hour. For a run that still has its copies of the code, after a change to how defects are found or counted |
| `/code-judge:compare <run>…` | Puts scorecards of the same task side by side, with cost and minutes, and says which result wins |
| `/code-judge:selftest` | Proves the judge on planted flaws, before anyone trusts a score |

**Install** (the first line adds the marketplace, one time):

```text
/plugin marketplace add lukaskellerstein/claude-my-marketplace
/plugin install code-judge@claude-my-marketplace
```

A score leaves a run folder, `.code-judge/<name>-<time>/`, with `scorecard.md`,
`scorecard.json` and an `evidence/` folder. The folder `.code-judge/` keeps itself out of git.

**This judge runs the project.** It runs the install, the start, the tests and the commands
that the docs give, outside the sandbox. Judge only a project that you trust to run.

## How to read a scorecard

- The first line is the total. A line above it that says `INVALID` or `Not complete` comes
  first: such a total is not final.
- The table has one row for each angle: its score, its weight, if it counts, and its lines.
- Every line that lost points names its evidence: a file and a line, or a file under
  `evidence/`.
- `n/a` is not 0. A check that cannot apply (a library has nothing to start), or a tool
  that cannot run, is `n/a`, and its points spread over the other checks of the angle.
- An angle with nothing to judge is 0: no test, no doc file, no deployment definition.

### What gives points

| Angle | Lines |
|:--|:--|
| Works | **Asked** 60 (task mode: passed items ÷ all items). **Defects** 25 × (1 − penalty ÷ budget), never under 0. The penalty is 10 for each P1 and 5 for each P2 that a second agent could show; findings with one cause count one time. The budget is 4 for each item of the checklist in task mode, and 25 in project mode. A secret in a file that is not a test is one P1, dependencies with a known hole are one P2. **Runs** 15: install, start, typecheck or build, lint, own tests |
| Code | 20 for each value. Three judges give a level from 1 to 5, the median counts, and a metric can cap it: copied code, an import cycle, a long or complex function, a dependency that no file uses |
| Tests | Caught breaks ÷ 10 × 100. A test command that is red before any break still counts: a break is caught when more tests fail. A flaky test takes 20 away. Coverage and "kept up to date" show, with no points |
| Docs | 25 each: **Start** (the install, start and test commands of the docs work), **Truth**, **Architecture**, **History** (specs, decision records, changelog) |
| Ship | 20 each: **Present**, **Builds**, **Valid**, **Safe**, **CI**. A Helm chart scores the same as a compose file: more infrastructure adds no point |

Every weight and every limit is in [`rubric.yaml`](rubric.yaml). The code holds none. A
scorecard records the rubric version, the plugin version, the judging model and the commit.

## A benchmark: task file and result file

Keep both outside the repo that the tools work in, so a tool cannot read them.

The **task file** is the same for every result of a task:

```yaml
task: kettlebird-001
idea: what the person asked for, in a few lines
technologies: [TypeScript on Node, SQLite, one process]
also_count: []            # optional: docs, ship
allowed_dependencies: []  # optional: with it, a dependency outside the list caps Technologies
checklist:
  - { id: K1, how: browser, text: 'The teas show in groups by kind' }
  - { id: K2, how: http, text: The page answers, url: /, expect: { status: 200 } }
  - { id: K3, how: measure, text: The page is fast, metric: responseMs, max: 300 }
```

An item with `expect` or `max` is decided by the script. Two testers walk the others, each
alone, and a third decides when they differ.

The **result file** says where one result is and how it runs:

```yaml
result: speckit-1.2.5-run1    # a label; no agent ever sees it
tool: speckit-1.2.5           # compare groups the runs of one tool by this
tree: { repo: ~/path/to/repo, ref: 84bfa8d }
start: { install: 'npm ci', run: 'node bin/start.mjs', health: 'http://localhost:4545/' }
checks: { test: ['npm test'] }      # optional: wins over what the script finds
units: [{ path: ., kind: ui }]      # optional: wins over the map
cost: { usd: 15.88, minutes: 51 }   # optional: for compare
```

## Compare: which result wins

`compare` does not print score ÷ cost. It applies one rule, with three limits of the rubric:

| The gap between two totals | Verdict |
|:--|:--|
| 5 points or less | The same outcome. The result that is cheaper and faster wins |
| 15 points or more | The better result wins, when it costs at most 1.25 times as much. Else the owner decides |
| between | The better result wins only when it is not more costly and not slower |

One run is one sample. With fewer than 3 runs of a tool, `compare` says that the gap can be
the noise of the tool.

## What makes the judges something to trust

- **Blind.** The judges and the reviewers read a copy with no `specs/`, `.specify/`, `.spex/`
  or `.claude/`, and the copy hides tool names and ids (`FR-012`, `T031`) in the code.
- **Evidence or nothing.** A reason with no real file and line is dropped. A judge that is
  left with no reason runs one more time.
- **Three runs, the median counts.** A value where the runs differ by 2 levels is `unstable`.
- **A finding must be shown.** A defect that no second agent can make visible does not count.
- **One cause counts one time.** Two reviewers can name one defect at two lines. A last agent,
  the merger, joins the shown findings that one change of the code repairs.
- **No reward for size.** No rule reads a count of files, tests, words or definitions.

## The script

`scripts/code-judge.mjs` is one built file, with no install step. Run it with no argument
for its commands. The skills call it in this order: `prepare`, `runs`, `ship`, `plan`, the
agents, `check-evidence`, `breaks`, `docs`, `checklist`, `total`.

The measuring tools are pinned and never installed globally: `lizard`, `complexipy`, `ruff`
and `pip-audit` through `uvx`; `typescript`, `biome`, `jscpd` and `c8` in
`~/.cache/code-judge/`; `gocognit` and `govulncheck` through `go run`; `gitleaks` and
`kubeconform` from their container images.

## Limits of version 0.2

- The proof (`/code-judge:selftest`) has not run in full. The weights and the limits are a
  first guess. Do not tune a tool against a score before the proof passes.
- A score is not cheap. The first one in task mode started 10 agents and cost about 20 USD.
  The first one in project mode, on a project with two code units, started 14 agents and
  cost about 27 USD. Each code unit adds three judges, and each 3,000 lines of code add a
  reviewer and a reproducer.
- The Defects line counts what the reviewers found, and that is a sample. Each reviewer
  reports at most 8 findings. From version 0.2 there is one reviewer for each slice of about
  3,000 lines, so their number follows the size of the code and not the number of units. A
  score of version 0.1 had one reviewer for each unit: its defect count does not compare
  with a count of version 0.2. In task mode the budget grows with the checklist. In project
  mode it is still 25, so five shown defects of the second level use it up.
- The "4 for each item" of the Defects budget was set after rounds 5 and 6 of the spex
  benchmark, with those results in view. It is fixed from round 7 on.
- Import cycles are measured for TypeScript and JavaScript only.
- The neutral lint finds no promise that nobody waits for.
- `pip-audit` and `govulncheck` give no level, so every known hole counts.
- A flaky test is seen at the level of a test command, in two runs.
- The Python adapter knows no start command. Give one in a result file, or Start is `n/a`.
- A container that needs settings to start gets half of the Builds points.

To develop: `npm install`, then `npm run check` (typecheck, build and tests).
