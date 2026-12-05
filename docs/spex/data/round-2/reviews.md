## T = plain (002)
- P1 0 · P2 1 (2h cookie, leak-related, own pick in plain) · P3 2 (failed seed leaves store empty; silent add fail)
- Not met: basket 2h not until order
- Tests: 97/97 unit, tsc clean; e2e skipped
- Owners: README.md start/stop/backup/restore, easy
- Size: ~1090 code (+33 scripts, 40 SQL), ~905 unit + 215 e2e; readability 5
## U = beads (002)
- P1 0 · P2 1 (2h cookie, from leaked memory) · P3 2 (qty >=10000 drops line; silent add fail)
- Not met: basket 2h not until order
- Tests: 66/66 unit; e2e skipped; tsc not run
- Owners: README.md start/stop/backup/restore, good
- Size: ~960 code, ~625 unit + 171 e2e; readability 5
## W = superpowers (002)
- P1 0 · P2 1 (2h cookie, from leaked memory) · P3 1 (header count includes sold-out pieces)
- Not met: basket 2h not until order
- Tests: 88/88 unit, tsc clean; e2e skipped
- Owners: README.md install/start/stop/backup/restore, easy (dead docs/ links)
- Size: ~820 TS + 293 CSS + 81 script, ~1260 unit + 189 e2e; readability 5
- UI in Czech (kosik/pridat, Není skladem) — its pick
## V = openspec (002)
- P1 0 · P2 1 (2h cookie, from leaked memory) · P3 2 (README points to removed openspec/ — blind-copy artifact; backup dir comment)
- Not met: basket 2h not until order
- Tests: 168/168 unit+integration, tsc clean; e2e skipped
- Owners: README.md start/stop/backup/restore/reset, easy
- Size: ~1560 code, ~2500 tests; readability 4 (much defensive code)
