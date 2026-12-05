# Test 1: build task T01

- finished: 2026-12-01 09:37
- model: opus
- transcript: agent-a1b70b80735398b73.jsonl

## Brief

```text
You are a developer on a small project. Build one task of a written plan, with its tests.

Folder: /private/tmp/claude-501/-Users-lukaskellerstein-Projects-Github-lukaskellerstein-claude-my-marketplace/87b5110a-215c-4f03-aacc-f8e18946b3b4/scratchpad/spextests/t1 (a git repo with one commit).

The plan is in `specs/001-store-catalog/`:
- `spec.md`: what and why, with the decisions D1, D2, ...
- `requirements.yaml`: the records, each with acceptance scenarios.
- `tasks.yaml`: the tasks T01 to T05. Its top (approach, boundaries, design) holds for every task.
- `contracts/`: the exact interfaces.

Your task: **T01** of `tasks.yaml`, and nothing else. No other task is built yet. (`public/photos/` already holds the 10 SVG files of T02.)

How to work:
- Read the record of your task (instructions, context, interfaces, done_when, paths), the top of `tasks.yaml`, and the records, decisions and contracts that it names.
- Write only the files in the `paths` of your task.
- No tests exist, and nobody else writes them. You write the tests of your task, in the test file that its paths name. They must prove the `done_when` of the task and every behavior that its instructions and contracts state, with the exact values of the plan. Write each test so that it fails when the behavior is wrong.
- Run the tests until they pass.
- No new dependency. Node v26 runs TypeScript files directly (`node file.ts`), and `node:sqlite` and `node:test` are built in. `node_modules` holds only `@playwright/test`: use no browser, and install nothing.
- Ports: never listen on 3000, 3107, 3108, 4545 or 4546 (another process on this machine may use them). A test that starts something listens on port 0, or finds a free port first.
- Temp files go under `$TMPDIR`. Stop every process you start. Do not edit `specs/`. Do not commit.

Report in at most 10 lines: the files you wrote, the tests (the command, how many, how many pass), anything of the task that you did not do, and anything in the plan that was wrong or unclear.
```

## Report

T01 is built, and its tests pass: `npm run test:unit` exits 0, with 14 tests, all passing.

- **Files written:** `src/catalog.ts`, `src/datafile.ts`, `src/datafile.test.ts`, `package.json` and `.gitignore`, all under `/private/tmp/claude-501/-Users-lukaskellerstein-Projects-Github-lukaskellerstein-claude-my-marketplace/87b5110a-215c-4f03-aacc-f8e18946b3b4/scratchpad/spextests/t1/`. In `package.json` I added `"type": "module"` and `"test:unit": "node --test 'src/**/*.test.ts'"`; the dependencies did not change. In `.gitignore` I added `data/` under a comment that says it holds the data file.
- **What the tests prove:**
  - `GROUPS` and `SEED` match the plan's literal values, copied into the test, and each photo name follows D4 and exists in `public/photos`.
  - A missing nested path gets its folder and a file with the 10 `SEED` products as ids 1 to 10.
  - A new file has the E3 columns and constraints, `user_version` 1, and the DELETE journal.
  - Reopening after an UPDATE of a stock returns the stored stock and still 10 products. A file the test made itself is listed as it is, with no seed added, and is byte for byte unchanged after open and close.
  - Products come back in id order, and after `close()` the folder holds only the data file.
  - The test also reads `package.json` and `.gitignore`, and runs `git check-ignore` on `data/kettlebird.db`.
- **Mutation check:** I broke the code 10 ways (WAL on, seeding an existing file, sorting by name, no recursive mkdir, no `user_version`, no stock CHECK, no close, and a changed seed text, group order or price). At least one test failed every time.
- **Beyond the plan:** `close()` can be called twice safely. If seeding a new file fails, the file is removed so the next start seeds again; no test covers this, because the failure cannot be caused without changing the code. Nothing of T01 was left undone.
- **Unclear in the plan:** `spec.md` and `tasks.yaml` both number their decisions D1, D2, … with different meanings; for example, spec D4 is the stock mark and tasks D4 is the photos. The plan never says which list a task's `design` refers to; I read it as `tasks.yaml`. The plan also does not give the order of `SEED`; I used the order of the `start.md` table, which sets the ids 1 to 10.
