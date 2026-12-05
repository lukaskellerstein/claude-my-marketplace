
===== 2026-11-17T06:46
No, the developer of task 17 does not read `tasks.yaml`. The script cuts a brief of 9.4 KB for it from all three files (288 KB). A split saves at most about 2.5% of the input tokens of a run, so I recommend that you do not split.

I measured this on your real run, spec 017 in `dex` (52 tasks, 150 tests, 86 records).

---

## 🟡 WARNINGS

- There is no data on review yet, because spec 017 has not reached `/spex:review`. By its rule the reviewer gets a slice too (`agents/reviewer.md:28`). Run the scan again after the review.
- If you split, the format goes from 3 to 4. Spec 017 is half built on format 3, and it builds a reader of `tasks.yaml` in Dex. Finish 017 before a format change.

---

## 🟠 PROBLEMS

Worst first. A split fixes only the third one.

- **Start of each agent:** each of the 79 subagent runs holds 58k tokens before its first tool call. No spec file is in it.
- **`spec.md`:** it is the most-read file, with 500 KB of `Read` calls. The analyst reads all 105 KB again for a correction.
- **`tasks.yaml`:** one planner run and one decider run read it whole, 110 KB each. `spex show <dir> T17` gives them one task.
- **Task brief:** 53% of the 52 briefs is the same text. T17 names no decision and gets all 12 (`src/commands/show.ts:171`).
- **Test developers:** 5 of 33 runs `grep` `tasks.yaml` and `spec.md`, against `agents/test-developer.md:31`. I did not check what the brief lacks.

---

## ⚪ DETAIL

**Who opens a whole YAML file**

| Agent | Its input | Whole file? |
|:--|:--|:--|
| developer | `spex show <dir> T17` | no, 0 of 23 runs |
| test developer | `spex show <dir> --tests TS01` | no, 0 of 33 runs |
| reviewer | `spex show <dir> --review --task T17` | not measured |
| planner | owns `tasks.yaml` | yes, 1 of 4 runs |
| decider | what the question names | yes, 1 of 5 runs |
| test analyst | owns `tests.yaml` | no, line ranges only |

**The scale**

The run so far has 1,874 turns. It wrote 9.3M input tokens into contexts, and read 219M tokens from cache.

| What went into contexts | Tokens | Share of 9.3M |
|:--|:--|:--|
| All text of the spec files | about 660k | 7% |
| Briefs from `spex show` | 218k | 2.3% |
| `spec.md`, read directly | up to 197k | 2.1% |
| The 3 YAML files, read directly | up to 228k | 2.5% |

- "Up to" is there because the output of a `grep` counts in full for the first file the command names.
- One token is 4 bytes here.
- The run is still live, so the counts move a little.

**One developer run**

A developer run holds about 119k tokens at its peak. The start is 58k, the brief is 2.5k, and the rest is code and command output. So the brief is about 2% of the run.

**What a split does give**

- The 2 whole reads of `tasks.yaml` (220 KB, about 55k tokens) become 2 small files.
- A `grep` costs the same in one file or in 52.
- The price is about 290 files in one spec folder, and format 4.
- Every loader and writer in `spex.mjs` changes, with the 183 tests and the reader in Dex.

**Why the files are big**

One task is 2.4 KB, one test is 0.7 KB, and one record is 0.7 KB. These sizes are normal. The files are big because the spec is big.

**The 58k start**

58k on each of the 1,640 subagent turns is about 95M of the 219M cache-read tokens. This is my estimate. I did not measure what is in the 58k. It is what a session loads before the brief.

**The task brief**

The task field `design` names the decisions that a task needs. The brief uses it for modules and entities, and ignores it for decisions. If you want one fix first, take this one. It cuts the task briefs by about a third.

**The scan scripts**

- `/private/tmp/claude-501/-Users-lukaskellerstein-Projects-Github-lukaskellerstein-claude-my-marketplace/28c81f21-b4d2-4e64-8be7-0bc6a95bd1e8/scratchpad/scan.mjs`
- `/private/tmp/claude-501/-Users-lukaskellerstein-Projects-Github-lukaskellerstein-claude-my-marketplace/28c81f21-b4d2-4e64-8be7-0bc6a95bd1e8/scratchpad/where.mjs`

Both take the folder of the session logs as the argument. They only read.

> Shape: FINDINGS. Why: I measured and changed nothing.
===== 2026-11-17T07:15
By the rules, 3 agent types open these files: the analyst, the planner and the test analyst. In the real run 7 agent types did, in 232 direct reads. Only 3 of those reads took a whole file.

---

## 🟡 WARNINGS

- The counts are upper limits. Spec 017 builds code that reads files named `tasks.yaml`, so some commands name a test fixture and not the plan. Read the numbers as "at most".
- The run has no review yet. It covers `/spex:plan` one time, `/spex:implement` two times and `/spex:comment` one time. Run the count again after `/spex:review`.

---

## 🟠 PROBLEMS

| File | Agent types | Agent runs, of 82 | Direct reads | Whole reads |
|:--|:--|:--|:--|:--|
| `tasks.yaml` (123 KB) | 7 | 41 | 92 | 2 |
| `tests.yaml` (107 KB) | 6 | 22 | 60 | 0 |
| `requirements.yaml` (57 KB) | 7 | 23 | 80 | 1 |

- **Rule against run:** 4 agent types go around `spex show`. They are the developer, the test developer, the decider and the main chat.
- **Kind of read:** 162 of the 232 reads are a `grep` for a name. A `grep` costs the same in one file or in 52.
- **Whole reads:** the planner read `tasks.yaml` (108 KB) and `requirements.yaml` (59 KB). The decider read `tasks.yaml` in two parts.

---

## ⚪ DETAIL

**The script**

The script ran about 470 times on spec 017. Nearly each call loads all three files from disk (`src/specs.ts:53`). This costs no tokens. The largest groups are `run` 194, `show` 134, `check` 67 and `gate` 27.

**Who opens the files, by the rules**

- `requirements.yaml`: the analyst writes it, and the planner reads it one time (`agents/planner.md:28`).
- `tasks.yaml`: the planner writes it.
- `tests.yaml`: the test analyst writes it.
- All other agents get their part from `spex show`.
- `/spex:new` does not touch them. The three files do not exist before `/spex:plan`.

**Agent runs that touched each file**

| Agent type | Runs | `tasks.yaml` | `tests.yaml` | `requirements.yaml` |
|:--|:--|:--|:--|:--|
| test developer | 33 | 10 | 5 | 5 |
| developer | 23 | 12 | 6 | 6 |
| analyst | 8 | 3 | 2 | 3 |
| test analyst | 5 | 5 | 5 | 4 |
| decider | 5 | 4 | 2 | 1 |
| planner | 4 | 4 | 0 | 2 |
| main chat | 3 | 3 | 2 | 2 |
| researcher | 1 | 0 | 0 | 0 |

**The 232 reads by kind**

| Kind | `tasks.yaml` | `tests.yaml` | `requirements.yaml` | All |
|:--|:--|:--|:--|:--|
| `grep` for a name | 64 | 41 | 57 | 162 |
| Line range (`Read` with offset, `sed -n`) | 17 | 15 | 21 | 53 |
| Small script that parses the file | 8 | 4 | 1 | 13 |
| Whole file | 2 | 0 | 1 | 3 |
| `cat`, cut to a 2 KB preview | 1 | 0 | 0 | 1 |

**The count script**

`/private/tmp/claude-501/-Users-lukaskellerstein-Projects-Github-lukaskellerstein-claude-my-marketplace/28c81f21-b4d2-4e64-8be7-0bc6a95bd1e8/scratchpad/count.mjs`

It takes the folder of the session logs as the argument, and it only reads.

> Shape: FINDINGS. Why: I counted and changed nothing.
===== 2026-11-17T07:34
Yes, do not split. Only 3 of the 232 direct reads took a whole file, and 162 are a `grep` that costs the same in one file or in 52. So a split saves at most about 2.5% of the input tokens, and it costs a format change in the script, the 183 tests and Dex.

One thing can change this. If the count after `/spex:review` shows that reviewers read whole files, look at it again.

> Shape: ANSWER, small. Why: you asked, I changed nothing.