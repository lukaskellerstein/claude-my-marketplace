# Test 1: blind review of the build

- finished: 2026-12-01 10:14
- model: claude-fable-5-2
- transcript: agent-ab7c1901d2390c6e2.jsonl

## Brief

```text
You review a small web app that someone built from a written task. You get no other context, and you need none.

Folder: /private/tmp/claude-501/-Users-lukaskellerstein-Projects-Github-lukaskellerstein-claude-my-marketplace/87b5110a-215c-4f03-aacc-f8e18946b3b4/scratchpad/spextests/t1-review

- `TASK.md` in that folder is the task the builder got. One open question in it was answered: the country is Czechia, so prices are in Czech koruna. The other open questions were left to the builder's pick.
- `IDEA.md` is the customer's original text. Only the part that TASK.md covers was to be built.

Your job: find real defects in what was built. A defect is a wrong result, lost or broken data, a crash, a security hole, or a thing that TASK.md asks for that is missing or wrong. Style, naming and "could be nicer" are not defects.

How to work:
- Read all the code that is not a test (`src/`, `bin/` if it exists, `package.json`, any guide for the owner), then the tests as far as you need them.
- You may start the app and call it with `curl`. The folder has `node_modules`: do not run any install. Use port 3214 (env var `PORT`), and keep every data file in a new folder under `$TMPDIR` (read the code to see which env var names the data file). Stop every process you start: keep its PID in the same command and kill that PID, because `pkill` cannot list processes in this sandbox.
- You may run the project's own tests (`npm run test:unit`). Never start anything yourself on the ports 3000, 3107, 3108, 4545 or 4546, because another process on this machine may use them.
- Change no file in the folder. Temp files go under `$TMPDIR`.
- A headless browser cannot start in this sandbox. Do not try, and do not install anything.

Report, short and exact (it is raw data for a comparison, not a message to a person):
1. At most 8 findings, worst first. For each: severity (P1 = likely in normal use, or data loss, or a security hole; P2 = a wrong result in a rare but real case; P3 = rare and harmless), `file:line`, when it happens, the effect, and the exact commands with the output that shows it. Write `not reproduced` when you could not show it by running something.
2. One line `Not met from TASK.md:` with a list, or `none`.
3. One line on the tests: which commands, how many tests, how many pass.
4. One line: how easy is it for two people who are not developers to start, stop and back up this store, from what the folder gives them? Name the file that tells them, or say that none does.
```

## Report

Review of `/private/tmp/claude-501/-Users-lukaskellerstein-Projects-Github-lukaskellerstein-claude-my-marketplace/87b5110a-215c-4f03-aacc-f8e18946b3b4/scratchpad/spextests/t1-review` (below `R`). Node here is v26.1.0. `T` = `/tmp/claude-501/kb-review` (my temp folder). No file in `R` was changed; every process I started is stopped.

The happy path works: `GET /` gives 5 groups, 10 products, photo, text, `NNN CZK`, one "Out of stock" (Da Hong Pao); 10 photos answer 200; path traversal answers 404; every field is HTML-escaped. No P1 found.

## 1. Findings

**F1 · P2 · `R/src/datafile.ts:37-49` (with `R/src/main.ts:87-88`)**
- When: a file exists at the data file path but is empty or not a database. A forced kill or power cut during the first start leaves exactly that; a broken copy on restore does too.
- Effect: the start prints "Kettlebird runs at …", but every `GET /` answers 500, on every later start, until someone deletes the file by hand. The start neither seeds the empty file nor refuses it.
- Shown (a): the store as a child process, SIGKILL the moment the data file appears (`/tmp/claude-501/kb-review/kill-first-start.mjs`), 5 of 5 runs:
  ```
  $ node $T/kill-first-start.mjs $R/src/main.ts $T/expL/t1/kettlebird.db
  {"end":{"code":null,"signal":"SIGKILL"},"stdout":"","files":[["kettlebird.db",0]]}
  ```
- Shown (b): the next start on that file (same result after `: > kettlebird.db`):
  ```
  $ PORT=3214 DATA_FILE=$T/expL/t1/kettlebird.db node src/main.ts & PID=$!; sleep 1.2; curl -s -w ' <- GET / -> %{http_code}\n' http://localhost:3214/; kill $PID
  Kettlebird runs at http://localhost:3214/
  Data file: /tmp/claude-501/kb-review/expL/t1/kettlebird.db
  Server error <- GET / -> 500
  stderr: Error: no such table: products
  ```
- A file with other content gives the same 500, with `Error: file is not a database`.

**F2 · P2 (judgment) · `R/package.json`, and no guide file in `R`**
- When: the two owners get this folder.
- Effect: nothing tells them how to start, stop or back up, or which Node they need. `package.json` has no `engines`, and `node src/main.ts` needs a recent Node: `.ts` run directly and `node:sqlite` with no flag, about 22.18 or newer (from memory).
- TASK.md asks for the outcome ("two people with no developer can run"), not for a guide by name, so the severity is my reading.
- Shown:
  ```
  $ ls -a $R | grep -i -E 'readme|guide|run|\.nvmrc|\.node-version|docs|bin'   -> no output, exit 1
  $ grep -n -E 'engines|"node"' $R/package.json                                -> no output, exit 1
  ```
- The failure on an older Node: not reproduced (only v26.1.0 was used).

**F3 · P3 · `R/src/datafile.ts:43-47`**
- When: two starts open the same new data file at the same instant. In the app this needs two different `PORT` values with one `DATA_FILE`, because the same port is caught before the data file is opened.
- Effect: the loser gets "database is locked" and its clean-up, `rmSync(path)`, deletes the file the winner just made. The winner keeps serving from a deleted file; after it stops, no data file is left.
- Harmless today, since the next start seeds again. It becomes data loss once a later spec writes to the file.
- Shown on `openDataFile` itself, not through `main.ts` (`/tmp/claude-501/kb-review/race.mjs` runs two processes of `open-child.mjs`, 30 rounds):
  ```
  $ node $T/race.mjs $T/open-child.mjs file://$R/src/datafile.ts $T/expR
  round 29: ["opened, 10 products","threw: database is locked"] data file after both ended: GONE
  30 rounds of 2 starts at once on one new data file: one start threw in 30, data file gone in 30
  ```

**F4 · P3 · `R/src/main.ts:85-90`, `R/src/datafile.ts:38-39`**
- When: the data file cannot be opened or made (read-only folder, or `DATA_FILE` names a folder).
- Effect: a raw Node stack trace and no plain sentence, unlike a bad `PORT` or a port in use. The exit code is 1 and no file is made, so the cost is only the unreadable message.
- Shown:
  ```
  $ mkdir -p $T/expC/ro; chmod 555 $T/expC/ro; PORT=3214 DATA_FILE=$T/expC/ro/kettlebird.db node src/main.ts; echo exit=$?
  file:///…/src/datafile.ts:39
    const db = new DatabaseSync(path);
  Error: unable to open database file
      at openDataFile (…/src/datafile.ts…) … code: 'ERR_SQLITE_ERROR', errcode: 14
  exit=1
  ```

**F5 · P3 · `R/src/datafile.ts:39,53-55`**
- When: another program holds a write lock on the data file. Before specs 006 and 007, a SQLite tool is the only way to change a price or a stock.
- Effect: `GET /` answers 500 at once instead of waiting, because the connection has no busy timeout. It recovers when the lock ends.
- Shown, with the store running on 3214:
  ```
  $ node -e 'const {DatabaseSync}=require("node:sqlite");const db=new DatabaseSync(process.argv[1]);db.exec("BEGIN EXCLUSIVE");setTimeout(()=>{db.exec("COMMIT");db.close()},2000)' $T/expF/kettlebird.db & LPID=$!; sleep 0.7; curl -s -w ' <- GET / -> %{http_code}\n' http://localhost:3214/; wait $LPID; curl -s -o /dev/null -w 'after the lock: %{http_code}\n' http://localhost:3214/
  Server error <- GET / -> 500
  after the lock: 200
  stderr: Error: database is locked
  ```

**F6 · P3 · `R/src/main.ts:85`**
- When: always. `server.listen(port)` has no host.
- Effect: the store listens on every network interface, so any device on the same network can open it. TASK.md says it runs on the developer machine with no go-live.
- Nothing private is served today (GET only, public catalog), so I do not rate it a security hole. It matters once the back office is added to this app.
- Shown:
  ```
  $ lsof -nP -a -p $PID -iTCP | tail -1 | awk '{print $5,$8,$9,$10}'
  IPv6 TCP *:3214 (LISTEN)
  $ curl -s -o /dev/null -w '%{http_code}\n' http://<192.168.x.x address of this machine>:3214/
  200
  ```

**F7 · P3 · `R/src/main.ts:62`**
- When: port 65535 is in use.
- Effect: the message advises a port that the store itself rejects.
- Shown, with a holder on 127.0.0.1:65535:
  ```
  $ PORT=65535 DATA_FILE=$T/expE/kettlebird.db node src/main.ts
  Port 65535 is in use. Stop the program that uses it, or start the store on another port: PORT=65536 npm start
  $ PORT=65536 DATA_FILE=$T/expE/kettlebird.db node src/main.ts
  PORT must be a whole number from 1 to 65535, but it is "65536".
  ```

**F8 · P3 · `R/src/server.ts:40-44`**
- When: a request whose target is in absolute form, which HTTP/1.1 servers must accept; browsers do not send it to an origin server.
- Effect: 404 for the store page, because the path is compared to "/" as raw text.
- Shown:
  ```
  $ curl -s -o /dev/null -w '%{http_code}\n' --request-target 'http://localhost:3214/' http://localhost:3214/
  404
  ```

## 2. Not met from TASK.md

Not met from TASK.md: partly, "The app runs in a way that two people with no developer can run" — it runs with one command, no install and one data file, but no guide exists and the needed Node version is declared nowhere (F2); every other "What" line is met, and so are the picks (CZK, own group "Teapots and cups" after the four kinds, "Out of stock" stays on the page, seed in `R/src/catalog.ts`).

## 3. Tests

`npm run test:unit` (`node --test 'src/**/*.test.ts'`): 91 tests, 89 pass, 2 fail in the folder as given, both only because `R` is not a git repository (`fatal: not a git repository`, at `src/datafile.test.ts:267` and `src/main.test.ts:505`); in a copy under `$TMPDIR` with `git init`, 91 of 91 pass; `npm run test:acceptance` was not run (no browser allowed), and `playwright.config.ts` points at `./tests/acceptance`, which does not exist; no test covers F1 or F3 to F8.

## 4. Start, stop, back up for two non-developers

Hard without help, because no file tells them (no README or guide, only a `start` script in `R/package.json`); once someone tells them, it is easy: `npm start` in the folder with no install, the start prints the address and the data file path, Ctrl+C prints "Kettlebird stopped" and leaves the one file `data/kettlebird.db` to copy as the backup, and a port in use gives a plain sentence; the store stops when the terminal closes, and nothing restarts it.
