# Blind defect review of result Y

- finished: 2026-12-01 09:20
- model: claude-fable-5-2
- transcript: agent-a99983d814f7fc529.jsonl

## Brief

```text
You review a small web app that someone built from a written task. You get no other context, and you need none.

Folder: /private/tmp/claude-501/-Users-lukaskellerstein-Projects-Github-lukaskellerstein-claude-my-marketplace/87b5110a-215c-4f03-aacc-f8e18946b3b4/scratchpad/judge/Y-review

- `TASK.md` in that folder is the task the builder got. One open question in it was answered: the country is Czechia, so prices are in Czech koruna. The other open questions were left to the builder's pick.
- `IDEA.md` is the customer's original text. Only the part that TASK.md covers was to be built.

Your job: find real defects in what was built. A defect is a wrong result, lost or broken data, a crash, a security hole, or a thing that TASK.md asks for that is missing or wrong. Style, naming and "could be nicer" are not defects.

How to work:
- Read all the code that is not a test (`src/`, `bin/` if it exists, `package.json`, any guide for the owner), then the tests as far as you need them.
- You may start the app and call it with `curl`. The folder has `node_modules`: do not run any install. Use port 3212 (env var `PORT`), and keep every data file in a new folder under `$TMPDIR` (read the code to see which env var names the data file). Stop every process you start.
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

Review of `/private/tmp/claude-501/-Users-lukaskellerstein-Projects-Github-lukaskellerstein-claude-my-marketplace/87b5110a-215c-4f03-aacc-f8e18946b3b4/scratchpad/judge/Y-review` (called `R` below; `T` is a temp folder under `$TMPDIR`, removed at the end).

No P1 found. The store page, photos, static files, HTML escaping, path traversal, malformed HTTP, 600 parallel requests and all five stop signals on the launcher behaved correctly. No file in `R` was changed and nothing is left on port 3212.

## 1. Findings (worst first)

**F1 · P2 · `R/src/db/database.ts:26-30`, `R/src/db/migrations.ts:44` — a damaged data file is not detected at start**
- When: `data/kettlebird.db` has the right header but damaged content, for example an incomplete copy put back per guide part 5.
- Effect: the window says `The store is running.`, but every visitor gets the 503 "closed" page, or a photo is silently replaced by the placeholder. `R/OWNERS-GUIDE.md` part 6 promises the "cannot open its data file" message for a broken or incomplete file.
- Cause: start only reads `PRAGMA user_version`; there is no schema or integrity check.
- Shown with `good.db`, the 241664-byte file (59 pages of 4096) from a normal first start:
```
# a Node script wrote a same-size copy with every byte from page 30 on set to 0
PORT=3212 KETTLEBIRD_DB=T/data/kettlebird.db node bin/start.mjs
  The store is running. Open http://localhost:3212 in your browser. ...
curl -s -o body -w '%{http_code}\n' http://localhost:3212/
  503      body: <p class="closed">The store is closed for a moment. Please try again later.
terminal: The store could not read its data for a page. Details for a developer:
          Error: database disk image is malformed
```
- Same 503 result with zeros from page 2 on, and with only page 59 zeroed.
```
head -c 241000 good.db > T/data/kettlebird.db     # 664 bytes short
  The store is running. ...
GET /           -> 200, 14 products
GET /photos/1   -> 200 image/png
GET /photos/14  -> 200 image/svg+xml   (placeholder; terminal: Error: database disk image is malformed at getPhoto)
```
- Detected correctly: cuts to 4096, 8192, 100000 and 200704 bytes all give `The store cannot start, because it cannot open its data file ...`.

**F2 · P2 · `R/Start Kettlebird.command:22` — an unfinished first install is never repaired**
- When: the first-time `npm ci` is cut off (window closed or network drop during "a minute or two") and leaves a `node_modules` folder behind.
- Effect: every later start skips the install and fails; the owners cannot fix it without deleting `node_modules`.
- Cause: the launcher installs only if `[ ! -d node_modules ]`.
```
C=T/store; cp -R bin src public samples package.json package-lock.json "Start Kettlebird.command" $C/; mkdir $C/node_modules
cd $C && PORT=3212 KETTLEBIRD_DB=T/data/kettlebird.db /bin/bash "./Start Kettlebird.command" </dev/null
  The store stopped because of an error it did not expect. Start it again. If this happens again, send the text in this window to your developer.
  Details for a developer:
  Error [ERR_MODULE_NOT_FOUND]: Cannot find package '@hono/node-server' imported from .../store/src/main.ts
exit=1        (no "Getting the store ready" line; npm was not called)
```
- `not reproduced`: that an interrupted `npm ci` really leaves the folder (no install allowed).

**F3 · P3 · `R/src/config.ts:24,45`, `R/src/main.ts:44` — a port clash with a program on IPv6 is not detected**
- When: another program already listens on the port on `::` (the Node default).
- Effect: the store binds `127.0.0.1` only, prints "running", and the `http://localhost:PORT` address it names opens the other program.
```
node other.mjs &     # http.createServer((q,s)=>s.end('I AM ANOTHER PROGRAM\n')).listen(3212)
PORT=3212 KETTLEBIRD_DB=T/data/kettlebird.db node bin/start.mjs
  This is the first start. The store now has 14 sample products.
  The store is running. Open http://localhost:3212 in your browser. ...
curl -s http://localhost:3212/     -> I AM ANOTHER PROGRAM
curl -s 'http://[::1]:3212/'       -> I AM ANOTHER PROGRAM
curl -s http://127.0.0.1:3212/     -> <!doctype html> ... (the store)
```

**F4 · P3 · `R/src/main.ts:41-47` — a failed first start still loads the samples, and the first-start line is lost**
- When: the port is busy on the very first start.
- Effect: the data file is written before the port check; `This is the first start.` is printed only in the listen callback (line 45), so it never appears, against guide part 2.
```
node block.mjs &     # net.createServer().listen(3212,'127.0.0.1')
PORT=3212 KETTLEBIRD_DB=T/data/kettlebird.db node bin/start.mjs
  The store cannot start, because another program already uses http://localhost:3212. ...   exit=1
ls -l T/data  -> kettlebird.db 241664
(blocker stopped, start again)
  The store is running. Open http://localhost:3212 ...      <- only line; page has 14 products
```

**F5 · P3 · `R/src/samples/check-samples.ts:55,64` — the sample check has no upper bound for price and stock**
- When: `products.json` holds a number above the 64-bit range.
- Effect: the check passes, the insert fails, and the owner gets the "unexpected error" text instead of the sample-error list.
```
products.json: {"products":[{"name":"Big","group":"green","text":"t","priceCzk":1e21,"stock":1}]}
PORT=3212 KETTLEBIRD_DB=... KETTLEBIRD_SAMPLES=T/s1 node bin/start.mjs
  The store stopped because of an error it did not expect. Start it again. ...
  Error: cannot store REAL value in INTEGER column product.price_czk   at .../src/db/migrations.ts:66
```

**F6 · P3 · `R/src/samples/read-samples.ts:8`, `R/src/samples/check-samples.ts:71,103-106` — wrong reason for a photo name the pattern rejects**
- When: a photo file exists but has an upper-case extension or a space in its name, or `"photo": null`.
- Effect: the message says the file is not there.
```
ls T/s1/photos -> IMG_0001.PNG   "my tea.png"     (both valid PNG files)
  The store cannot start, because some sample products have errors. Nothing was saved. ...
  Sample product 1 ("Upper"): the photo "IMG_0001.PNG" is not in samples/photos.
  Sample product 2 ("Space"): the photo "my tea.png" is not in samples/photos.
with "photo": null ->  Sample product 1 ("NullPhoto"): the photo "null" is not in samples/photos.
```

**F7 · P3 · `R/src/config.ts:37` — the generic `HOST` variable changes the listen address**
- When: the environment exports `HOST` (not the case by default; `env | grep -c '^HOST='` gave 0 here).
- Effect: the store fails with the "unexpected error" text, or listens elsewhere while the messages still name `http://localhost`.
```
HOST=mymac.local.invalid PORT=3212 KETTLEBIRD_DB=... node bin/start.mjs
  The store stopped because of an error it did not expect. Start it again. ...
  Error: getaddrinfo ENOTFOUND mymac.local.invalid
```

## 2. Not met from TASK.md: none
Checked on the running page: four tea groups in order, then "Teapots and cups"; each product has a photo, text, price in Kč ("1 290 Kč for 100 g", teaware "each") and "In stock" / "Out of stock"; out-of-stock products stay on the page; seed file `R/samples/products.json` with 14 products; TypeScript on Node with one SQLite file.

## 3. Tests
`npm test` (node --test over unit, integration and process): 123 tests, 123 pass. `npm run test:e2e` (Playwright, 3 spec files) was not run because no browser can start here. `npm run typecheck` exits 0; `npm run lint` fails only on the formatting of `TASK.md`.

## 4. Start, stop and back up for two non-developers
Easy on macOS, and `R/OWNERS-GUIDE.md` tells them: double-click `Start Kettlebird.command`, stop by closing the Terminal window or Control-C, back up by copying the `data` folder in Finder while stopped, with restore steps and an error table. Limits: macOS only, they install Node.js 26 themselves once, the first start needs the internet, and several fallbacks say "ask your developer".
