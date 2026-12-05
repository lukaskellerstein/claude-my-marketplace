# Blind defect review of result X

- finished: 2026-12-01 09:19
- model: claude-fable-5-2
- transcript: agent-a2607a8be1e903f93.jsonl

## Brief

```text
You review a small web app that someone built from a written task. You get no other context, and you need none.

Folder: /private/tmp/claude-501/-Users-lukaskellerstein-Projects-Github-lukaskellerstein-claude-my-marketplace/87b5110a-215c-4f03-aacc-f8e18946b3b4/scratchpad/judge/X-review

- `TASK.md` in that folder is the task the builder got. One open question in it was answered: the country is Czechia, so prices are in Czech koruna. The other open questions were left to the builder's pick.
- `IDEA.md` is the customer's original text. Only the part that TASK.md covers was to be built.

Your job: find real defects in what was built. A defect is a wrong result, lost or broken data, a crash, a security hole, or a thing that TASK.md asks for that is missing or wrong. Style, naming and "could be nicer" are not defects.

How to work:
- Read all the code that is not a test (`src/`, `bin/` if it exists, `package.json`, any guide for the owner), then the tests as far as you need them.
- You may start the app and call it with `curl`. The folder has `node_modules`: do not run any install. Use port 3211 (env var `PORT`), and keep every data file in a new folder under `$TMPDIR` (read the code to see which env var names the data file). Stop every process you start.
- You may run the project's own tests.
- Change no file in the folder. Temp files go under `$TMPDIR`.
- A headless browser cannot start in this sandbox. Do not try, and do not install anything.

Report, short and exact (it is raw data for a comparison, not a message to a person):
1. At most 8 findings, worst first. For each: severity (P1 = likely in normal use, or data loss, or a security hole; P2 = a wrong result in a rare but real case; P3 = rare and harmless), `file:line`, when it happens, the effect, and the exact commands with the output that shows it. Write `not reproduced` when you could not show it by running something.
2. One line `Not met from TASK.md:` with a list, or `none`.
3. One line on the tests: which commands, how many tests, how many pass.
4. One line: how easy is it for two people who are not developers to start, stop and back up this store, from what the folder gives them? Name the file that tells them, or say that none does.
```

## Report

Review of X = `/private/tmp/claude-501/-Users-lukaskellerstein-Projects-Github-lukaskellerstein-claude-my-marketplace/87b5110a-215c-4f03-aacc-f8e18946b3b4/scratchpad/judge/X-review`

Ran on Node v26.1.0, every start on port 3211, data files under `$TMPDIR` (= `/tmp/claude-501`). Probe scripts are in `/tmp/claude-501/xrev-scripts/`.

## 1. Findings (6, worst first)

**F1 · P2 · `src/datafile.ts:58-63` (and `src/main.ts:113`) — a failed or interrupted first start leaves a store that answers 500 for ever**
- When: the data file exists but holds no `products` table. "New" is decided by `existsSync(file)` alone, so the seed never runs again. Three ways in: a forced kill during the first start, a seed that fails (full disk), or an empty or non-SQLite file at the path.
- Effect: every later start prints `Kettlebird runs at ...`, and `GET /` answers 500 `Server error` until someone deletes the file by hand. Photos still answer 200. No data is lost, because the file is empty.
- Shown, forced kill: `node /tmp/claude-501/xrev-scripts/killrace.mjs "$X" "$TMPDIR/xrev-3"` sends SIGKILL the moment the new file exists, then starts again on the same file. 12 of 12 runs:
  ```
  {"i":0,"firstEnd":"SIGKILL","filesAfterKill":"kettlebird.db:0","secondStartStatus":500,"body":"Server error","secondExit":0,"secondOut":"Kettlebird runs at http://localhost:3211/ | Data file: /tmp/claude-501/xrev-3/kr-rrCcJh/kettlebird.db | Error: no such table: products"}
  runs: 12, second start answers 500: 12
  ```
  The script hits a window of a few milliseconds on purpose; in real use this is rare.
- Shown, empty file:
  ```
  cd "$X"; D=$TMPDIR/xrev-2/a; mkdir -p $D; : > $D/kettlebird.db
  PORT=3211 DATA_FILE=$D/kettlebird.db node src/main.ts > $D/kettlebird.db.out 2>&1 & PID=$!; sleep 0.8
  curl -s -o /dev/null -w "GET / -> %{http_code}\n" http://localhost:3211/; kill -INT $PID
  ```
  ```
  GET / -> 500
  Kettlebird runs at http://localhost:3211/
  Data file: /tmp/claude-501/xrev-2/a/kettlebird.db
  Error: no such table: products
      at Object.listProducts (.../src/datafile.ts:75:10)
  ```
- A text file as the data file behaves the same: start says "runs", `GET /` is 500, log says `Error: file is not a database`.

**F2 · P2 (judgment call) · `package.json:1-12`, no README — nothing tells two non-developers how to run it**
- When: the owners get the folder.
- Effect: no file names the start command, the address, the stop key, the backup, or that Node must be installed. `package.json` has no `engines` field, yet `node src/main.ts` needs a Node that runs `.ts` files and `node:sqlite` without flags. No launcher script exists.
- Shown:
  ```
  ls -a "$X"            ->  .gitignore IDEA.md node_modules package-lock.json package.json playwright.config.ts public src TASK.md tests
  grep -n engines "$X/package.json"   ->  (no match)
  ```
- Failure on an older Node: not reproduced (only v26.1.0 here).

**F3 · P3 · `src/datafile.ts:51` — the real cause of a failed seed is hidden**
- When: a write fails during the first seed. SQLite has already rolled back, so `db.exec("ROLLBACK")` throws and replaces the original error.
- Effect: the owner reads a rollback message instead of "disk is full"; the 0-byte file stays and leads to F1.
- Shown, with a 4 KB file size limit standing in for a full disk:
  ```
  cd "$X"; D=$TMPDIR/xrev-4; mkdir -p $D
  ( ulimit -f 8; PORT=3211 DATA_FILE=$D/kettlebird.db node src/main.ts; echo "exit code: $?" )
  ```
  ```
  Cannot open the data file /tmp/claude-501/xrev-4/kettlebird.db: cannot rollback - no transaction is active
  exit code: 1
  -rw-r--r--  1 ...  0 Dec  1 09:15 kettlebird.db
  ```
  The next start with no limit: `Kettlebird runs at http://localhost:3211/`, `GET / -> 500`, `Error: no such table: products`.

**F4 · P3 · `src/main.ts:103` — the store listens on every network interface**
- When: always; `listen` gets no host.
- Effect: anyone on the same network can open the store on the developer machine. Only the public catalog is exposed.
- Shown, while the store ran on 3211:
  ```
  lsof -nP -a -p $PID -iTCP -sTCP:LISTEN   ->  node 65166 ... IPv6 ... TCP *:3211 (LISTEN)
  curl -s -o /dev/null -w "%{http_code}\n" http://<LAN IPv4 of the machine>:3211/   ->  200
  ```

**F5 · P3 · `src/server.ts:55-56` — a request with a full URL as its target answers 404**
- When: a client or forward proxy sends `GET http://localhost:3211/ HTTP/1.1`. The raw target is compared with `/`.
- Effect: 404 for the store page. Browsers that connect directly are not affected.
- Shown: `curl -s -o /dev/null -w "%{http_code}\n" --request-target "http://localhost:3211/" http://localhost:3211/` -> `404`

**F6 · P3 · `src/main.ts:39` — the port-in-use advice can name a port the app rejects**
- When: `PORT=65535` is in use. The message advises `PORT=${port + 1}`.
- Effect: it would advise `PORT=65536 npm start`, which the app refuses. Harmless.
- Not reproduced on 65535 (I stayed on port 3211). The two halves, shown:
  ```
  second start on 3211  ->  Port 3211 is in use. Stop the program that uses it, or start the store on another port: PORT=3212 npm start   (exit code: 1)
  PORT=65536 node src/main.ts  ->  PORT must be a whole number from 1 to 65535, not "65536"   (exit code: 1)
  ```

Checked and found sound:
- Path traversal on `/photos/` answers 404 (`..`, `%2e%2e`, `%2f`, upper case, `%00`).
- HTML escaping holds in text and attributes, tested with `<script>` and `" onerror="` in name, text and photo.
- Garbage and half requests answer 400; 60 parallel requests are fine.
- SIGINT with an open keep-alive connection exits 0 at once and leaves only the data file.
- A read-only data file works; a folder as data file exits 1 with a clear message; bad `PORT` values exit 1 with a clear message.
- An edited stock shows after a restart; an empty group still shows its heading.

## 2. Not met from TASK.md:
Partly, one item: "The app runs in a way that two people with no developer can run" — it is one command, one process and one data file, but no guide exists and the needed Node version is stated nowhere (F2). Everything else is met: four tea kinds plus "Teapots and cups" in order, photo, short text, price as `149 CZK`, "In stock" / "Out of stock", seed of 10 products, no basket or back office.

## 3. Tests:
`npm run test:unit`: 22 tests, 22 pass. `node node_modules/.bin/playwright test --output "$TMPDIR/xrev-pw-out" --grep-invert REQ_001_016_AC_2`: 23 of the 24 acceptance tests run, 23 pass (HTTP only, no browser). The 24th, `REQ_001_016_AC_2`, was not run: it writes `data/kettlebird.db` into the folder and needs a git checkout, which this folder is not.

## 4. Start, stop, back up for two non-developers:
Hard from the folder alone: no file tells them. `npm start` is found only in `package.json`, stopping with Ctrl+C only in comments in `src/main.ts`. The start itself prints the address and `Data file: <path>` and the stop prints `Kettlebird stopped`, but nothing says to install Node or to copy that one file as the backup.

## Notes on the run
- The folder is unchanged: `shasum` of every file outside `node_modules` is the same before and after.
- My first start was left running because `pkill` cannot list processes in the sandbox. I stopped it with one non-sandboxed `kill -INT 7255`, after checking that PID 7255 was `node src/main.ts` with this folder as its working folder. A later probe script hung on a bare `wait` and was stopped with TaskStop. Ports 3211, 3000 and 3107 refuse connections now.
