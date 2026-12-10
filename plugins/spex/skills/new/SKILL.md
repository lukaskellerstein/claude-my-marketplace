---
name: new
description: Turn your words into specs and Beads tickets. Takes an idea, a change to a spec, or a bug, as text or as a file path. Shows the split, the stack and the open questions, each with a pick, for your ok, then writes one spec file per part and one epic per spec with its tasks, commits and pushes.
disable-model-invocation: true
argument-hint: <your words, or a file path>
allowed-tools: Bash(bd *), Bash(git *), Bash(ls *), Bash(rm specs/.plan.json), Read, Write, Edit, Glob, Grep
---

# spex new

The person's words: $ARGUMENTS

You turn words into spec files and tickets. You write no code. Work in this session, with
no subagents.

## 1. Read

- Words that name a file or a folder: read it. That file is the words.
- `ls specs/` and `bd list --all --type epic --json`: the specs and epics that exist.
- `specs/CHANGES.md`, if it is there: a build is not finished, and each line says what it
  made differently from the plan. Plan with what the lines say. Do not edit the file.
- `bd list --status deferred -l later --json`: the work that an earlier build filed for
  later. If the words ask for one of these tickets, it is a change: `bd undefer <id>`, then
  `bd update <id> --parent <epic> --remove-label later`.
- `README.md` and `CLAUDE.md`. Read the code only as far as you need to place the words.
- `bd where` finds no Beads database: stop, `NEXT /spex:init`.

## 2. The kind

| The words say | Kind | You will |
|:--|:--|:--|
| a new thing to build | idea | write new specs and epics |
| a rule, a limit or a screen of an existing spec must change | change | edit that spec, then its tickets |
| something works wrong now | bug | file one bug ticket |

Words can hold more than one kind. Handle each part. If the words show that a spec itself
is wrong, it is a change, not a bug.

## 3. The split (idea)

- One spec is one part that a person can use or see on its own, and that one build session
  can finish: about 3 to 8 tasks. A whole product is many specs.
- Order the specs: each one builds on the ones before it. The first one is the smallest
  thing that runs.
- Data first. When a later spec adds to data that an earlier spec makes (for example the
  sizes of a tea, each with its own price and stock), the earlier spec makes that data in
  full: its tables, fields and seed values. The later spec adds only the screens and the
  rules, so it does not reshape older code.
- Each task is one change. Its acceptance criteria are things a test can check. The build
  makes all the tasks of an epic in one pass, with one commit. Priority: P1 for the main
  path of the spec, P2 for the rest, P3 for polish.
- Each task names the spec's Acceptance lines that it makes true. Every Acceptance line
  has at least one task. A line with no task needs a task, or it is a question.
- Add an order only where a task needs another one first. Write it as "B needs A", never
  as "A comes before B". The epic of a spec needs the epics it builds on.
- Cover all the words. Go through them line by line. Each part lands in the "Your words"
  of one spec, or under "Not this" of the spec it touches, with the reason. A part that you
  cannot place is a question.

## 4. One screen, then wait

Show, in one reply:

1. First line: `NEW · <n> specs · <m> tasks`, or `NEW · change to 003`, or `NEW · bug in 003`.
2. The split: each spec with its number, name, one line of what, and its task titles. For a
   change: the spec lines that change and the tickets you add or close. For a bug: the ticket.
3. The stack: the language, the frameworks and the data store that the specs are built on.
   - The words, the code in the repo or `CLAUDE.md` name it: one line,
     `Stack: <the stack>, from <the words | the repo | CLAUDE.md>`, and no question.
   - Otherwise (the repo has no code yet, or the words add a new part, for example a
     frontend to an API): one question for each open topic. The topics are the backend
     language and framework, the frontend (how the pages are made) and its framework, and
     the data store. Ask only the topics that the specs need: a CLI has no frontend.
   - Your pick: the smallest stack that fits the words. Few packages, one process, and pages
     made on the server, unless the words need a rich UI in the browser.
   - The test runner, the type check, the lint and the package manager follow the stack.
     They go under "My picks".
4. Questions: at most 8. The stack comes first, then the points below, then the rest. Ask
   only what changes the specs, the tickets or the stack. Number them 1, 2, 3 across the
   whole screen.
   - Each question has one line of context, then 2 to 4 choices lettered A, B, C, one line
     each with what it gives and what it costs, then `My pick: <letter>`. A yes-or-no
     question has no letters.
   - These points are always a question or a listed pick, never a silent choice: money
     (currency, country, prices, tax, shipping and its rules), outside services and
     accounts (payment, mail, storage, hosting), law (privacy, terms, consumer rights),
     and who signs in and how the first account is made.
   - A pick for an outside service is a local fake behind one interface, with no real
     account, unless the words name a real one. A pick never adds hosting or deployment
     that the words do not ask for.
   - Every other open point gets your own pick, listed under "My picks", one line each.
5. Left out: the parts of the words that no spec builds, one line each, with the spec whose
   "Not this" holds them.
6. Last line: `ok takes every pick, writes the specs and tickets, commits and pushes · or answer like: ok, 2B, 3: <your words>`.

Then stop and wait. Write nothing before the answer.

## 5. The answer

- `ok`, or words such as "go with your picks": every pick.
- `2B` or `2 B`: choice B of question 2. `2 yes` or `2 no` for a yes-or-no question.
- `3: <text>`: the person's own answer to question 3.
- A question that the answer does not name keeps its pick. `ok, 2B` means every pick,
  except choice B for question 2.
- Words about another part of the screen (a line under "My picks", the split) change that
  part.
- If the answer changes the split (a spec, a task or an acceptance line), show only the
  changed part on one short screen, with the same last line, and wait again. Otherwise,
  write at once.
- If you cannot tell what a part of the answer means, ask again about that part only.

## 6. Write

**Idea.**

1. Write each spec as `specs/NNN-name.md`, from the template below. NNN is the next free
   three-digit number. The name is 2 to 4 words in kebab-case. Each answer and each pick
   goes under Decisions of the spec that it shapes, with where it came from:
   `(answer 2B)`, `(answer 3: "<the person's words>")`, or `(my pick, ok)`. The stack
   goes into the first spec.
2. Write the whole plan to `specs/.plan.json` and run `bd create --graph specs/.plan.json --json`.
   It prints the id of each key. Then `rm specs/.plan.json`.
   - One node per epic: `"type": "epic"`, title `NNN Name`, `spec_id`, `priority`,
     `description`, and `acceptance_criteria` with the spec's Acceptance lines.
   - One node per task: `"type": "task"`, `parent_key` (its epic), `spec_id`, `priority`,
     `description` and `acceptance_criteria`.
   - Write the text fields as "Ticket text" below says.
   - An edge `{"from_key": "B", "to_key": "A", "type": "blocks"}` means B needs A.
   - `commit_message`: `spex new: <spec numbers>`.
3. Write each epic id into the `Epic:` line of its spec file.

**Change.**

1. Edit the spec: What and Acceptance. Add a line under Changes: the date, what changed,
   the person's words in quotes, and the ticket ids.
2. New work: `bd create "<title>" -t task -p <n> --parent <epic> --spec-id <path> --description $'…' --acceptance $'…'`.
   If the epic is closed, `bd reopen <epic>` first. Work that no longer applies:
   `bd close <id> --reason "changed on <date>: <why>"`.
3. The epic keeps the spec's Acceptance: `bd update <epic> --acceptance $'- A1 …\n- A2 …'`
   with the whole new list, written as "Ticket text" says, also when the old text was not a
   list. An epic with no description gets one in the same call:
   `--description $'Spec: …\n\n<the Why>'`.

**Bug.**

`bd create "<title>" -t bug -p <n> --spec-id <path> --description $'<what happens, the steps to see it, the person\'s words in quotes>' --acceptance $'- <what is true after the fix>'`.
P0: data is lost, or nobody can use the main path. P1: a main path is wrong. P2: the rest.
The spec file does not change for a bug.

**Then, for every kind:**

1. If a file in `specs/` changed: `git add specs/ && git commit -m "spex: <kind> <spec numbers>"`.
2. If `git remote get-url origin` works: `git push`, then `bd dolt push`. If a push fails,
   stop, and show the error and the command.

## 7. Reply

- First line: `NEW · done · <kind> <spec numbers>`.
- A table: spec, epic id, number of tasks. For a bug: the ticket id.
- Picks that an answer changed, and that the person has not seen (for example the tools
  after a new stack): one line each, with the spec and the D-number, so the person can
  change them before the build.
- Pushed, or not, and why.
- Last line: `NEXT /spex:build all` (every ready epic, in this session), and the epic it will
  start with. The board: `b9s`.

## Ticket text

The board (`b9s`) shows these fields as Markdown, and it does not show `spec_id`. It shows
a title as plain text, so a title has no backticks and no other Markdown.

- **Epic `description`:** `Spec: \`specs/NNN-name.md\`` on the first line, a blank line,
  then the spec's Why.
- **Task `description`:** what the task does, in one or two lines. A blank line, then
  `Covers: A3, A5`, the spec's Acceptance lines that this task makes true.
- **`acceptance_criteria`:** one list item for each check, one line each. An epic has the
  spec's lines with their numbers (`- A1 …`). A task or a bug has `- …`.

In the plan file, a new line is `\n`. On the command line, write the text as `$'…\n…'`,
and a `'` in it as `\'`.

## The spec file

Keep it to about one screen. Status does not go here: it lives in Beads.

```markdown
# NNN Name

Epic: <id>

## Why
<1 to 3 sentences: the reason, in the person's terms>

## What
- <what is true when this spec is done>

## Not this
- <what this spec leaves out, and which spec has it>

## Acceptance
- A1 <one thing a test or a person can check>

## Your words
> <the lines of the person's text that this spec comes from, word for word>

## Decisions
- D1 <date> <a pick or an answer, and why, in one line> (answer 2B)

## Changes
- <date> <what changed> · "<the person's words>" · <ticket ids>
```

Under "Your words", quote words that came in the command word for word. For words from a
file in the repo, write the file and the line numbers in place of a copy.
