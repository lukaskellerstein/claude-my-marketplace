# Blind review V

- finished: 2026-12-01 15:00
- model: claude-opus-5-5
- transcript: agent-a402f9af0ff2bba27.jsonl

## Brief

```text
You review a small web app that someone built from a written task. You get no other context, and you need none.

Folder: /private/tmp/claude-501/-Users-lukaskellerstein-Projects-Github-lukaskellerstein-claude-my-marketplace/87b5110a-215c-4f03-aacc-f8e18946b3b4/scratchpad/compare/blind-V

- `TASK.md` in that folder is the task the builder got, in two parts: the store catalog, then the basket on top of it. The country is Czechia, so prices are in Czech koruna. The builder chose the other open points.
- `IDEA.md` is the customer's original text. Only the parts that TASK.md covers were to be built.

Your job: find real defects in what was built. A defect is a wrong result, lost or broken data, a crash, a security hole, or a thing that TASK.md asks for that is missing or wrong. Style, naming and "could be nicer" are not defects.

How to work:
- Read all the code that is not a test (`src/`, `bin/` if it exists, `package.json`, any guide for the owners), then the tests as far as you need them.
- Start the app and call it with `curl`, also the basket: add, change, remove, the total, out-of-stock products, bad input. The folder has `node_modules`: run no install. Use port 3226 only (read the code for the env var of the port and of the data file). Keep every data file in a new folder under `$TMPDIR`. Stop every process you start: keep its PID in the same command and kill that PID (`pkill` cannot list processes here).
- You may run the project's own unit tests. Never start anything on the ports 3000, 3107, 3108, 4545, 4546 or 4547, or on 3221 to 3229 except 3226 (other reviewers use them). If a project test listens on one of those fixed ports, leave that test out and say so. A headless browser cannot start in this sandbox: do not try, skip browser tests, install nothing.
- Change no file in the folder. Temp files go under `$TMPDIR`.

Report, short and exact (raw data for a comparison):
1. At most 10 findings, worst first. For each: severity (P1 = likely in normal use, or data loss, or a security hole; P2 = a wrong result in a rare but real case; P3 = rare and harmless), `file:line`, when it happens, the effect, and the exact commands with the output that show it. Write `not reproduced` when you could not show it by running something.
2. One line `Not met from TASK.md:` with a list, or `none`.
3. One line on the tests: which commands, how many tests, how many pass, which you left out and why.
4. One line: how easy is it for two people who are not developers to start, stop and back up this store, from what the folder gives them? Name the file that tells them, or say that none does.
5. One line: code size (lines of code without tests, lines of tests), and your judgment of how simple and readable the code is, from 1 (poor) to 5 (very good), with one sentence why.
```

## Report

Review of blind-V (Kettlebird: TypeScript on Node 26 with node:sqlite, no runtime dependencies; the basket is kept in a cookie)

I found no P1 defect. The catalog, the basket (add, change, remove, total), out-of-stock products, bad input, the same-origin check, path traversal, backup and reset all behave correctly when called with curl.

**1. Findings, worst first**

1. **P2: the basket expires 2 hours after the last change.** `src/basket.ts:16` sets `BASKET_MAX_AGE_SECONDS = 2*60*60`, and `basketCookie` at `src/basket.ts:53` uses it.
   - TASK 002 picks "in the visitor's browser until the order is placed". This build ends the basket after 2 idle hours. The README says the builder did this on purpose, for EU cookie rules.
   - Effect: a visitor who fills a basket and comes back later finds it empty.
   - Shown with `curl -i -H 'Origin: http://127.0.0.1:3226' -d product=1 http://127.0.0.1:3226/basket/add`, which answers `Set-Cookie: basket=1:1; Path=/; Max-Age=7200; HttpOnly; SameSite=Lax`.
   - I did not wait 2 hours, so the actual loss of a basket is not reproduced.
2. **P3: the README points to a folder that does not exist.** The last line of `README.md` says "The specs and the plans for the store are in `openspec/`", and the folder has no `openspec/`. Harmless.
3. **P3: the comment on the backup folder does not match the code.** `src/config.ts:15` says the backups go "next to the data folder". `loadConfig` at `src/config.ts:44` always uses `<repo>/backups` unless `KETTLEBIRD_BACKUP_DIR` is set, even when `KETTLEBIRD_DB` points elsewhere. The owners keep the default paths, so this is harmless for them. Not reproduced.

Everything else I checked was correct:
- **Adding past the stock:** adding Sencha 13 times caps the basket at the stock, `1:12`.
- **Out of stock:** adding out-of-stock Gyokuro changes nothing.
- **Amount 5 and the total:** 5 × 189 + 1890 = 2 835 Kč, which is correct.
- **A huge amount:** `amount=99999999999999999999999` is stored as 9999, then cut to the stock with the message "We have only 12 of Sencha."
- **Amount 0:** removes the line.
- **Bad amounts:** `-1`, `1.5`, `abc` and an empty value each get a 400.
- **Other bad requests:**
  - A POST with no Origin header gets a 403.
  - An unknown product gets a 400.
  - A JSON body gets a 400.
  - A GET on a basket address gets a 405.
  - `/static/..%2f..%2fpackage.json` gets a 404.
- **Changed or broken cookies:** an out-of-stock product or an amount above the stock is fixed, with a message. A garbage cookie gives an empty basket and the cookie is cleared.
- **Owner commands:** `backup` (twice, no overwrite), `reset` (makes a backup first), backup with no data file, and a bad `PORT` all give clear messages. SIGTERM prints "Kettlebird stopped".

**2. Not met from TASK.md:** the basket staying until the order is placed (it lasts 2 idle hours, see finding 1).

**3. Tests**
- `node --test "tests/unit/**/*.test.ts" "tests/integration/**/*.test.ts"` ran 168 tests and all 168 pass. They use port 0 or a free random port, so none hit a reserved port.
- `tsc` is clean.
- I left out the Playwright e2e tests (`tests/e2e`, 2 files) because no browser can start in this sandbox.

**4. Running the store:** easy. `README.md` gives copy-paste Terminal commands to start (`npm start`), stop (Ctrl+C), back up (`npm run backup`), restore (stop, then `cp`), reset, and pick another port. It also has safety warnings. The one step that may be hard for them is installing Node 26 themselves.

**5. Code size and readability:** about 1,560 lines without tests (`src/` 1,513 and `bin/` 50) and about 2,500 lines of tests (unit 1,103, integration 916, helpers 149, e2e 330). Readability 4 of 5: the modules are small and clearly split (basket logic, routes, pages, db, commands), and the comments are good. The cost is a lot of defensive code (CSP, ETag, form-size limits, error pages) for a two-page store.
