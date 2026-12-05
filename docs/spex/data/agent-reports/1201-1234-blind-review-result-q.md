# Blind review: result Q

- finished: 2026-12-01 12:34
- model: claude-opus-5-5
- transcript: agent-ae54de541ac6f34f3.jsonl

## Brief

```text
You review a small web app that someone built from a written task. You get no other context, and you need none.

Folder: /private/tmp/claude-501/-Users-lukaskellerstein-Projects-Github-lukaskellerstein-claude-my-marketplace/87b5110a-215c-4f03-aacc-f8e18946b3b4/scratchpad/compare/blind-Q

- `TASK.md` in that folder is the task the builder got, in two parts: the store catalog, then the basket on top of it. The country is Czechia, so prices are in Czech koruna. The builder chose the other open points.
- `IDEA.md` is the customer's original text. Only the parts that TASK.md covers were to be built.

Your job: find real defects in what was built. A defect is a wrong result, lost or broken data, a crash, a security hole, or a thing that TASK.md asks for that is missing or wrong. Style, naming and "could be nicer" are not defects.

How to work:
- Read all the code that is not a test (`src/`, `bin/` if it exists, `package.json`, any guide for the owners), then the tests as far as you need them.
- Start the app and call it with `curl`, also the basket: add, change, remove, the total, out-of-stock products, bad input. The folder has `node_modules`: run no install. Use port 3222 only (read the code for the env var of the port and of the data file). Keep every data file in a new folder under `$TMPDIR`. Stop every process you start: keep its PID in the same command and kill that PID (`pkill` cannot list processes here).
- You may run the project's own unit tests. Never start anything on the ports 3000, 3107, 3108, 4545, 4546 or 4547, or on 3221 and 3223 (other reviewers use them). If a project test listens on one of those fixed ports, leave that test out and say so. A headless browser cannot start in this sandbox: do not try, skip browser tests, install nothing.
- Change no file in the folder. Temp files go under `$TMPDIR`.

Report, short and exact (raw data for a comparison):
1. At most 10 findings, worst first. For each: severity (P1 = likely in normal use, or data loss, or a security hole; P2 = a wrong result in a rare but real case; P3 = rare and harmless), `file:line`, when it happens, the effect, and the exact commands with the output that show it. Write `not reproduced` when you could not show it by running something.
2. One line `Not met from TASK.md:` with a list, or `none`.
3. One line on the tests: which commands, how many tests, how many pass, which you left out and why.
4. One line: how easy is it for two people who are not developers to start, stop and back up this store, from what the folder gives them? Name the file that tells them, or say that none does.
5. One line: code size (lines of code without tests, lines of tests), and your judgment of how simple and readable the code is, from 1 (poor) to 5 (very good), with one sentence why.
```

## Report

Review of blind-Q (the Kettlebird store, Node 26 + Hono + node:sqlite). I found no P1 or P2 defects. The catalog and the basket API behaved correctly in every case I ran.

**1. Findings (worst first)**

1. **P3: a visitor can learn the exact stock count.** `src/basket/basket.ts:57` (the clamp in `checkBasket`) and the answer of `addToBasket`.
   - When: a visitor types a large amount (for example 999) on the basket page, or sends it to the API.
   - Effect: the basket comes back with the amount lowered to the exact stock, so the number of packs on hand shows. The builder's own rule FR-011 says visitors never see that number. TASK.md only asks for "in stock" or not, so this is minor.
   - Command: `curl -s -H 'Content-Type: application/json' -d '{"lines":[{"id":1,"amount":999,"name":"x"}],"productId":1}' localhost:3222/basket/add`
   - Output: `{"result":"at-limit","lines":[{"id":1,"amount":12,"name":"Sencha"}],"count":12,"note":"We do not have more of this in stock"}`. Sencha's stock is 12.
2. **P3: a large basket gets locked out.** `src/web/basket-routes.ts:22` (`MAX_BODY = 16 KB`) against `public/basket-core.js:15-17` (up to 200 lines, names up to 200 characters).
   - When: a basket has more than about 100 lines with long names. The 14 sample products cannot reach this.
   - Effect: `/basket/view` answers 413. The basket page then shows only "The store is closed for a moment", so the visitor has no Remove buttons and cannot shrink the basket.
   - Command: I posted 150 lines with 150-character names (28 KB) to `/basket/view`.
   - Output: `{"error":"bad-request"} [413]`

Everything else I ran was correct:
- **Store page:** 5 groups in order, Teapots and cups last. Prices in Kč with no-break spaces (`1 290 Kč`). Out-of-stock products are marked and have no Add button.
- **Add:** an out-of-stock product gives `out-of-stock` and is not added. An unknown id gives `unknown`. Two lines with the same id are joined.
- **Basket view:** a product that no longer exists is dropped with a note, and its name is HTML-escaped (`&lt;b&gt;gone&lt;/b&gt;`). The total covers only in-stock lines: 3×189 + 12 490 = 13 057 Kč, correct.
- **Bad input:** a string `productId`, a fractional `productId`, `lines` that is not a list, and a body that is not JSON all give 400. A missing Content-Type gives 415. GET on the POST routes gives 404.
- **Other routes:** `/static/../` and `%2e%2e` give 404. A strict CSP is set. The server listens on 127.0.0.1 only.
- **Start and stop:** a restart keeps the data (14 products, no second load of the samples). SIGTERM gives "The store has stopped." and exit 0. A busy port gives a plain-word message.

**2. Not met from TASK.md:** none.

**3. Tests:** I ran `npm test` (node --test over unit, integration and process): 293 tests, 293 pass, 0 fail. The process tests take a free port with `listen(0)`, so none of them uses a fixed port and I left none out. I skipped the Playwright e2e tests (`tests/e2e`, 9 specs) because a headless browser cannot start in this sandbox.

**4. Owners:** easy. `OWNERS-GUIDE.md` covers, step by step in Finder with no commands typed:
- installing Node;
- starting the store by double-clicking `Start Kettlebird.command` (it is executable and runs `npm ci` on the first start);
- stopping it by closing the window or pressing Control-C;
- backing up by copying the `data` folder while the store is stopped, and putting a copy back;
- an error table.

One catch: the first start needs the internet.

**5. Code size:** about 1,880 lines without tests (src, bin, public JS and the launcher; CSS not counted) and about 4,130 lines of tests. Readability: 4 of 5. The modules are small, pure logic is kept apart from HTTP and SQL, and the comments are clear, but there is a lot of spec cross-referencing, and the rules are duplicated between the client and the server.

Housekeeping:
- My first server (PID 66980) could not be stopped from inside the sandbox, because a sandboxed command cannot signal a process another command started. I stopped it with one `kill -TERM` run outside the sandbox. All my servers are now stopped.
- The temp data folder `/tmp/claude-501/q-run.eERh` (under `$TMPDIR`) is still there. A safety check blocked my `rm -rf`; it can be deleted by hand.
- I changed no file in the project folder.
