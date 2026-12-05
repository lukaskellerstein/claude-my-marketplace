# Test 1: build task T05

- finished: 2026-12-01 10:05
- model: opus
- transcript: agent-a7be74b24f2727976.jsonl

## Brief

```text
You are a developer on a small project. Build one task of a written plan, with its tests.

Folder: /private/tmp/claude-501/-Users-lukaskellerstein-Projects-Github-lukaskellerstein-claude-my-marketplace/87b5110a-215c-4f03-aacc-f8e18946b3b4/scratchpad/spextests/t1 (a git repo).

The plan is in `specs/001-store-catalog/`:
- `spec.md`: what and why, with the decisions D1, D2, ...
- `requirements.yaml`: the records, each with acceptance scenarios.
- `tasks.yaml`: the tasks T01 to T05. Its top (approach, boundaries, design) holds for every task, and a task's `design` names decisions of `tasks.yaml`, not of `spec.md`.
- `contracts/`: the exact interfaces.

Your task: **T05** of `tasks.yaml`, the last one, and nothing else. T01, T03 and T04 are done (`src/catalog.ts`, `src/datafile.ts`, `src/page.ts`, `src/settings.ts`, `src/server.ts`, `src/main.ts`, each with tests): read their code. `src/main.ts` has a marked comment where the work of T05 goes.

How to work:
- Read the record of your task (instructions, context, interfaces, done_when, paths, requirements), the top of `tasks.yaml`, and the records, decisions and contracts that it names.
- Write only the files in the `paths` of your task. Do not change any other file.
- No tests exist for your task, and nobody else writes them. You write the tests of your task, in the test file that its paths name. They must prove the `done_when` of the task and every acceptance scenario of the requirements that the task names, with the exact values of the records and the contracts. A scenario about a real start or a real stop is proved by a real one: the test runs `npm start` as a child process, on a free port and with a data file in a new temp folder, and stops it. Write each test so that it fails when the behavior is wrong.
- Run all tests (`npm run test:unit`) until they pass.
- No new dependency. Node v26 runs TypeScript files directly (`node file.ts`), and `node:sqlite` and `node:test` are built in. `node_modules` holds only `@playwright/test`: use no browser, and install nothing.
- Ports: never listen on 3000, 3107, 3108, 4545 or 4546 (another process on this machine may use them). Where a record names such a port (for example 3108 for the port in use), use a free port in its place: a test finds a free port first, and holds it with its own listener to make it busy.
- Temp files go under `$TMPDIR`. Stop every process you start: keep its PID or child handle and kill that, because `pkill` cannot list processes in this sandbox. Do not edit `specs/`. Do not commit.

Report in at most 10 lines: the files you wrote, the tests (the command, how many, how many pass), anything of the task that you did not do, and anything in the plan that was wrong or unclear.
```

## Report

T05 is done and `npm run test:unit` passes: 91 of 91, 8 runs in a row. 15 of those tests are new, in `src/main.test.ts`, and all pass.

- **Files written:** `src/main.ts` (filled in at the marked comments) and the new `src/main.test.ts`, in `/private/tmp/claude-501/-Users-lukaskellerstein-Projects-Github-lukaskellerstein-claude-my-marketplace/87b5110a-215c-4f03-aacc-f8e18946b3b4/scratchpad/spextests/t1/`. No other file was touched and nothing was committed.
- **Port check:** before listen, a 300 ms TCP connect to 127.0.0.1 and to ::1. A port in use, found by the check or by EADDRINUSE from listen, prints the exact message of the plan and exits with code 1 before the data file is opened.
- **Stop:** SIGINT or SIGTERM closes the server and all connections, closes the data file, prints "Kettlebird stopped" and exits 0. A second signal while it stops is ignored.
- **Real starts:** each scenario starts `npm start` (or `node src/main.ts`) on a free port, with its data file in a new temp folder, then kills it. A busy port is held by the test's own listener: on 127.0.0.1, with no host, and on ::1. They cover REQ-001-016 AC-1 and AC-2, REQ-001-018 AC-1, done_when, and the plan's cases (a), (b) and (c).
- **Checked against wrong code:** I broke `main.ts` and `.gitignore` 17 ways, one at a time, and every broken version failed at least one test.
- **Not done:** nothing of the task was left out. The test for the EADDRINUSE fallback uses a preload that makes every connect fail, because that fallback cannot be reached for real in a test. AC-2 makes a throwaway git repo in a temp folder and commits there; your project repo was not touched.
- **A bug the plan does not cover:** Ctrl+C under npm reaches node twice. If npm's copy arrived while node was shutting down, node ended by SIGINT instead of code 0; this made one full suite run fail. `main.ts` now calls `process.exit(0)` as soon as "Kettlebird stopped" is written, and a test covers it.
- **Plan was wrong or unclear on:**
  - The prompt says the tests run `npm start`, but `tasks.yaml` says they spawn `process.execPath` with `src/main.ts`; I used both.
  - The `tasks.yaml` test list leaves out REQ-001-016 AC-2 (the data file stays out of git), so I added it.
  - With PORT=65535 the message suggests `PORT=65536`, which is not a valid port.
  - Whether the data file is closed cannot be seen on disk, so that test watches `close()` through a preload.
