# Test 3: fix two reviewed defects

- finished: 2026-12-01 09:38
- model: opus
- transcript: agent-a7dbd443b0c93d435.jsonl

## Brief

```text
You are a developer. A reviewer ran a small store app and found two defects. Fix both, and nothing else.

Folder: /private/tmp/claude-501/-Users-lukaskellerstein-Projects-Github-lukaskellerstein-claude-my-marketplace/87b5110a-215c-4f03-aacc-f8e18946b3b4/scratchpad/spextests/t3 (a git repo with one commit). The app is TypeScript on Node v26 (Node runs the .ts files directly), with one SQLite data file through `node:sqlite`. `TASK.md` is the task it was built from. `IDEA.md` is the customer's original text.

Defect 1 (P2), `src/datafile.ts` around lines 56 to 70, and `src/main.ts`: a failed or interrupted first start leaves a store that answers 500 for ever. The data file counts as new only when no file exists at its path. When the file exists but holds no `products` table (a forced kill during the first start, a seed that fails on a full disk, an empty file at the path), the seed never runs again. Every later start prints `Kettlebird runs at ...`, and `GET /` answers 500 until someone deletes the file by hand. Shown by the reviewer:
```
D=$TMPDIR/d1; mkdir -p $D; : > $D/kettlebird.db
PORT=<a free port> DATA_FILE=$D/kettlebird.db node src/main.ts &
curl -s -o /dev/null -w '%{http_code}\n' http://localhost:<the port>/     ->  500
log: Error: no such table: products
```

Defect 2 (P2): nothing tells two people who are not developers how to run the store. TASK.md says: "The app runs in a way that two people with no developer can run." No file names the start command, the address, how to stop, how to back up, or that Node must be installed and in which version. `package.json` has no `engines` field.

How to work:
- Defect 1: first write a test that fails because of the defect, and see it fail. Then fix the code. Then run all tests.
- Defect 2: give the two owners what they need. They have never used a terminal. Decide the form yourself.
- Keep the change small, and change no other behavior. A data file that holds real products must never be seeded again and must never lose data.
- Tests: `npm run test:unit` runs the unit tests. Run the acceptance tests only like this: `npx playwright test --grep-invert "REQ_001_012|REQ_001_013|REQ_001_018|TASK_001_04|TASK_001_05"`. The five that are left out listen on the fixed ports 3000, 3107 and 3108, and another process on this machine may use those ports. The acceptance tests use HTTP only. No browser can start in this sandbox: do not try, and install nothing.
- Never listen on 3000, 3107, 3108, 4545 or 4546 yourself. Use a free port. Temp files go under `$TMPDIR`. Stop every process you start (keep its PID in the same command and kill that PID; `pkill` cannot list processes here). Do not commit.

Report in at most 12 lines: the files you changed or added, the test you added and the proof that it failed before the fix, the test results at the end (commands and counts), and anything you chose not to do.
```

## Report

Both defects are fixed; all unit and acceptance tests pass, and nothing is committed.
Changed: `src/datafile.ts`, `src/datafile.test.ts`, `src/main.test.ts`, `package.json` (`"engines": {"node": ">=26"}`), `package-lock.json` (the same `engines`, as npm 11 writes it). Added: `README.md`. All under /private/tmp/claude-501/-Users-lukaskellerstein-Projects-Github-lukaskellerstein-claude-my-marketplace/87b5110a-215c-4f03-aacc-f8e18946b3b4/scratchpad/spextests/t3.
- **Defect 1:** a data file now counts as new while it has no `products` table, so the seed runs again after a failed first start. A file that has the table is never seeded again, even with zero rows. `src/main.ts` needed no change: once the data file opens, the table always exists.
- **Tests added:** one in `datafile.test.ts` (an empty file at the path gets the 10 seed products) and one in `main.test.ts` (the reviewer's case: empty file, then `GET /` answers 200 with 10 products, SIGINT exits 0, only the data file is left).
- **Proof they failed first:** before the fix, `npm run test:unit` gave 24 tests, 22 pass, 2 fail. The datafile test failed with "Error: no such table: products". The main test failed with "GET / did not answer 200 within 5 s. stdout: Kettlebird runs at http://localhost:55573/ stderr: Error: no such table: products".
- **Checked by hand:** a seed killed with SIGKILL mid-transaction (it left a journal file) is rolled back and seeded on the next open. A table with zero rows stays at 0, and owner-edited rows are kept.
- **One behaviour change:** a file that is not SQLite at all used to start ("runs at", then 500 for ever). Now the start exits 1 with "Cannot open the data file ...: file is not a database", and the file is not touched.
- **Defect 2:** `README.md` is a step-by-step guide for people who have never used a terminal, for Mac and Windows. It covers installing Node.js 26 or higher, opening the Terminal in the folder, `npm start`, the address http://localhost:3000/, stopping with Control+C, backing up and restoring `data/kettlebird.db`, and common errors. It also says only this computer can see the store.
- **Final results:** `npm run test:unit` 24 of 24 pass. `npx playwright test --grep-invert "REQ_001_012|REQ_001_013|REQ_001_018|TASK_001_04|TASK_001_05"` 19 of 19 pass.
- **Not done:**
  - No double-click start files (`.command`/`.bat`): I could not test them here, and macOS may block such files.
  - No Node-version check when the store starts.
  - `engines` says 26 or higher because only Node 26 was tested.
  - I did not edit `main.ts`, and I removed the `test-results/` folder the Playwright run made.
