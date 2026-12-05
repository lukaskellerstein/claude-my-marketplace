---
description: "Reference: browser tests — why a script test never starts a browser here, and where a browser check goes instead."
---

# Browser tests — session tests, not scripts

Script tests run as sandboxed Bash commands (`npx playwright test --grep "{ids}"`).
In that sandbox, macOS refuses the Mach port that Chromium needs, so the browser
crashes at launch:

```
bootstrap_check_in org.chromium.Chromium.MachPortRendezvousServer: Permission denied (1100)
```

That is the sandbox, not the code. Do not route around it.

## The rule

- **Script tests use HTTP only.** Use the Playwright `request` fixture (or plain
  Node `fetch`). Never the `page`, `context` or `browser` fixture. Prices, stock,
  orders, the basket, emails and the back office API are all tested this way.
- **A check that needs a browser is a session test.** A tester performs it with
  the Playwright MCP that the spex plugin bundles. That MCP is not wrapped by the
  Bash sandbox, and it starts Chromium.
- A red script test with `browserType.launch` or `MachPortRendezvousServer` in
  its log is a test bug: the test used a browser fixture.

## When this changes

If the sandbox ever lets Chromium start (an entry in `sandbox.excludedCommands`
in `.claude/settings.json`), browser script tests become possible. Change this
rule first, then write them.
