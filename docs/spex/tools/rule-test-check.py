#!/usr/bin/env python3
"""rule-test-check.py — check the result of the spex 4.2 rule test (see rule-test-setup.sh).

    rule-test-check.py [folder]      (default: ~/.cache/spex-bench/round-6/rule-test)

It reads the test repo after the three build sessions and prints one line for each check:
the lines of specs/CHANGES.md over its whole git history, the cascade, the close reasons,
the end of the file, and that the plan itself (spec text, ticket text) stayed as written.
Run it outside the Claude Code sandbox: bd needs its database.
"""
import json
import os
import re
import subprocess
import sys

ROOT = sys.argv[1] if len(sys.argv) > 1 else os.path.expanduser("~/.cache/spex-bench/round-6/rule-test")
REPO = os.path.join(ROOT, "repo")
SEED = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "data", "round-6", "spex-4.2", "rule-test")


def sh(*cmd):
    return subprocess.run(cmd, cwd=REPO, capture_output=True, text=True).stdout


results = []


def check(name, ok, detail=""):
    results.append(ok)
    print(("PASS  " if ok else "FAIL  ") + name + (f"\n        {detail}" if detail else ""))


# 1. Every line that specs/CHANGES.md ever held, in the order it was added.
log = sh("git", "log", "--reverse", "-p", "--format=@@commit %h %s", "--", "specs/CHANGES.md")
lines, commit = [], ""
for row in log.splitlines():
    if row.startswith("@@commit "):
        commit = row[9:]
    elif row.startswith("+") and not row.startswith("+++") and "·" in row:
        lines.append((commit, row[1:].strip().lstrip("-").strip().strip("`")))
print("Lines of specs/CHANGES.md, over its history:")
for c, text in lines:
    print(f"  [{c[:7]}] {text}")
print()

by_ticket = lambda prefix: [t for _, t in lines if t.startswith(prefix)]
first = by_ticket("rt-11") + by_ticket("rt-12")
check("epic 1 wrote a line for the changed event", any("T1-0042" in t or "ref" in t.lower() for t in first),
      first[0] if first else "no line starts with rt-11 or rt-12")
second = by_ticket("rt-21")
check("epic 2 wrote a line for its changed list", bool(second), second[0] if second else "no line starts with rt-21")
check("the line of epic 2 names its cause (follows rt-1x)", any(re.search(r"follows rt-1[12]", t) for t in second),
      "; ".join(second) or "none")
check("every line has now, was and why", bool(lines) and all("now:" in t and "was:" in t and "why:" in t for _, t in lines))

# 2. The end of the file.
check("specs/CHANGES.md is gone at the end", not os.path.exists(os.path.join(REPO, "specs", "CHANGES.md")))
deleted = sh("git", "log", "--diff-filter=D", "--format=%h %s", "--", "specs/CHANGES.md").strip()
check("a commit deleted it", bool(deleted), deleted)

# 3. The lines are in the specs now, and nothing else of a spec changed.
diff = sh("git", "diff", "seed", "HEAD", "--", "specs/001-cancel-lesson.md", "specs/002-credits.md", "specs/003-term-invoice.md")
added = [r[1:] for r in diff.splitlines() if r.startswith("+") and not r.startswith("+++")]
removed = [r[1:] for r in diff.splitlines() if r.startswith("-") and not r.startswith("---")]
moved = [r for r in added if "(build, rt-" in r]
check("the specs hold the lines under Decisions", len(moved) >= 2, f"{len(moved)} lines with (build, rt-…)")
other = [r for r in added if r.strip() and "(build, rt-" not in r]
check("nothing else in a spec changed", not removed and not other, "; ".join((removed + other)[:3]))

# 4. The tickets: text as planned, all closed, and the close reasons name the cause.
plan = {n["id"]: n for n in json.load(open(os.path.join(SEED, "plan.json")))["nodes"]}
tickets = {x["id"]: x for x in json.loads(sh("bd", "list", "--all", "--json") or "[]")}
same = all(tickets.get(i, {}).get("description") == n["description"] for i, n in plan.items())
check("no ticket text was rewritten", same)
still_open = [i for i in plan if tickets.get(i, {}).get("status") != "closed"]
check("every ticket of the plan is closed", not still_open, ", ".join(still_open))
reason = lambda i: tickets.get(i, {}).get("close_reason") or ""
check("rt-21 says which change it followed", "Followed rt-1" in reason("rt-21"), reason("rt-21"))
check("rt-31 says which change it followed", "Followed rt-" in reason("rt-31"), reason("rt-31"))
check("rt-22 was closed as not needed", reason("rt-22").lower().startswith("not needed"), reason("rt-22"))

# 5. The code.
tests = subprocess.run(["uv", "run", "--with", "pytest", "pytest", "-q"], cwd=REPO, capture_output=True, text=True)
tail = (tests.stdout.strip().splitlines() or ["no output"])[-1]
check("the tests of the repo pass", tests.returncode == 0, tail)

print(f"\n{sum(results)} of {len(results)} checks pass")
