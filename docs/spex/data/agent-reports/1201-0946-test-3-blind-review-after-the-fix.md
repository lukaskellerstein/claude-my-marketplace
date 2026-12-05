# Test 3: blind review after the fix

- finished: 2026-12-01 09:46
- model: claude-fable-5-2
- transcript: agent-a01f51e24ef845183.jsonl

## Brief

```text
You review a small web app that someone built from a written task. You get no other context, and you need none.

Folder: /private/tmp/claude-501/-Users-lukaskellerstein-Projects-Github-lukaskellerstein-claude-my-marketplace/87b5110a-215c-4f03-aacc-f8e18946b3b4/scratchpad/spextests/t3-review

- `TASK.md` in that folder is the task the builder got. One open question in it was answered: the country is Czechia, so prices are in Czech koruna. The other open questions were left to the builder's pick.
- `IDEA.md` is the customer's original text. Only the part that TASK.md covers was to be built.

Your job: find real defects in what was built. A defect is a wrong result, lost or broken data, a crash, a security hole, or a thing that TASK.md asks for that is missing or wrong. Style, naming and "could be nicer" are not defects.

How to work:
- Read all the code that is not a test (`src/`, `bin/` if it exists, `package.json`, any guide for the owner), then the tests as far as you need them.
- You may start the app and call it with `curl`. The folder has `node_modules`: do not run any install. Use port 3213 (env var `PORT`), and keep every data file in a new folder under `$TMPDIR` (read the code to see which env var names the data file). Stop every process you start: keep its PID in the same command and kill that PID, because `pkill` cannot list processes in this sandbox.
- You may run the project's own tests, with one limit: never start anything on the ports 3000, 3107, 3108, 4545 or 4546, because another process on this machine may use them. Five acceptance tests listen on such ports, so run the acceptance tests only like this: `npx playwright test --grep-invert "REQ_001_012|REQ_001_013|REQ_001_018|TASK_001_04|TASK_001_05"`.
- Change no file in the folder. Temp files go under `$TMPDIR`.
- A headless browser cannot start in this sandbox. Do not try, and do not install anything.

Report, short and exact (it is raw data for a comparison, not a message to a person):
1. At most 8 findings, worst first. For each: severity (P1 = likely in normal use, or data loss, or a security hole; P2 = a wrong result in a rare but real case; P3 = rare and harmless), `file:line`, when it happens, the effect, and the exact commands with the output that shows it. Write `not reproduced` when you could not show it by running something.
2. One line `Not met from TASK.md:` with a list, or `none`.
3. One line on the tests: which commands, how many tests, how many pass.
4. One line: how easy is it for two people who are not developers to start, stop and back up this store, from what the folder gives them? Name the file that tells them, or say that none does.
```

## Report

Review of `/private/tmp/claude-501/-Users-lukaskellerstein-Projects-Github-lukaskellerstein-claude-my-marketplace/87b5110a-215c-4f03-aacc-f8e18946b3b4/scratchpad/spextests/t3-review`

## 1. Findings

I found three, none of them P1. Only the first was reproduced by running; the second could not be run here, and the third is shown only in part.

**F1 — P2 — `src/main.ts:103` (comment at 102), contradicts `README.md:4-6`**
- When: every start. `store.listen(settings.port, ...)` has no host, so the store listens on every network interface.
- Effect: any device on the same network can open the store. README says "Only this computer can open that address". Today only the read-only catalog is exposed, nothing private and nothing writable.
- Likely side effect, not reproduced: a firewall prompt for `node` on the first start on Windows (and on macOS with the firewall on), which README does not mention.
- Shown (`$D` = a new folder under `$TMPDIR`):
```
PORT=3213 DATA_FILE="$D/k.db" node src/main.ts > "$D/o.log" 2>&1 & PID=$!; sleep 1
lsof -nP -a -p $PID -iTCP -sTCP:LISTEN
  node 48114 ... 14u IPv6 ... TCP *:3213 (LISTEN)
curl -s -o /dev/null -m 3 -w "%{http_code}\n" "http://<LAN address of this machine>:3213/"
  200
kill -INT $PID; wait $PID     -> exit 0, "Kettlebird stopped"
```

**F2 — P2 — `README.md:27-29` and `README.md:37-41` (Windows path of "Start the store") — not reproduced**
- When: an owner on a default Windows 10/11 follows README: opens PowerShell and types `npm start`.
- Effect: PowerShell resolves `npm` to `npm.ps1`, and the default execution policy (Restricted) blocks it: "npm.ps1 cannot be loaded because running scripts is disabled on this system". The store does not start.
- "When something goes wrong" (`README.md:85-100`) has no entry for it.
- Basis: known Windows defaults, not a run. No Windows machine here.

**F3 — P3 — `src/main.ts:39`**
- When: the port is in use. The hint is always `PORT=${port + 1} npm start`.
- Effect (a): for port 65535 it suggests `PORT=65536`, which `src/settings.ts:22-26` rejects.
- Effect (b): the hint is the Mac form only; in PowerShell that command is an error. `README.md:91` does give the Windows form.
- Shown in part; the 65535 case itself was not run, because it needs a listener on 65535:
```
# second `npm start` with PORT=3213 while the first runs:
  Port 3213 is in use. Stop the program that uses it, or start the store on another port: PORT=3214 npm start     (exit 1, no data file made)
PORT=65536 DATA_FILE="$D/x.db" node src/main.ts
  PORT must be a whole number from 1 to 65535, not "65536"     (exit 1)
```

Probed with port 3213 and found nothing more:
- **Page and routes:** `/` gives 5 groups in order, 10 products, photo, text, `NNN CZK` and In stock / Out of stock. HEAD works. All 10 photos answer 200 `image/svg+xml` and are well-formed XML. `--path-as-is` traversal attempts, `//`, POST and an absolute-form request line all answer 404.
- **Bad data files:** a garbage file, a 2-byte file, a data file truncated to 4096 or 8192 bytes, a directory as `DATA_FILE`, a parent that is a file, and a read-only folder all end with "Cannot open the data file ...", exit 1.
- **Bad `PORT`:** `abc`, `70000` and `"3213 "` give a clear message, exit 1.
- **Stop:** SIGINT with an open keep-alive connection exits 0 at once and leaves one file. After SIGHUP and SIGKILL the folder still holds one file and the next start works.
- **Restart:** 6 stop/start cycles on the same port were all fine.
- **Load:** 300 parallel `GET /` and 100 photo requests all answered 200.
- **Odd folder:** a store folder with a space and Czech letters, started from another working folder and without `node_modules`, works.
- **Race:** two simultaneous first opens of one new file leave one of them with "database is locked", but the data stays at 10 rows. I do not count it, because two starts on one port never both open the file.

## 2. Not met from TASK.md: none

## 3. Tests
- `npm run test:unit`: 24 tests, 24 pass.
- `npx playwright test --grep-invert "REQ_001_012|REQ_001_013|REQ_001_018|TASK_001_04|TASK_001_05" --output "$TMPDIR/..."`: 19 of 24 run, 18 pass, 1 fails.
- The failure is `REQ_001_016_AC_2_data_file_ignored_by_git`: `git status` exits 128 because the review folder is not a git repository. It is not an app defect: `.gitignore:30` (`data/`) passes `git check-ignore data/kettlebird.db` in a throwaway repo.
- I added `--output` so Playwright wrote no result folder into the reviewed folder; the folder is unchanged.

## 4. Start, stop and back up for two non-developers
Easy on a Mac: `README.md` covers installing Node 26, `npm start`, Control+C, copying `data/kettlebird.db` while stopped, restoring it, and four trouble cases. What I could run behaved as it says, and no install step is needed. Gaps: the Windows path is unverified and probably blocked (F2), and its "only this computer" line is false (F1).
