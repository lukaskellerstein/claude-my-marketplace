#!/usr/bin/env python3
"""cost5.py — cost, tokens and time of one tool's sessions, priced at list prices (round 5).

    cost5.py <tool>=<session id>,<session id>,... ...

Each session is found under ~/.claude/projects/*/<id>.jsonl, with its subagents
(<id>/subagents/*.jsonl). Tokens are priced by the model named in each turn, at the list
prices of the claude-api skill (cached 2026-11-03), with cache writes split into the
5-minute and the 1-hour kind as the transcript records them.

Time:
  wall     first to last timestamp of the tool's sessions
  working  the sum of the gaps between timestamps that are 3 minutes or shorter, so the
           time the tool waited for the person (or the person was away) does not count
"""
import glob
import json
import os
import sys
from datetime import datetime

# USD per million tokens: input, 5-minute cache write, 1-hour cache write, cache read, output
PRICES = {
    "claude-sonnet-5-5": (2.00, 2.50, 4.00, 0.10, 10.00),
    "claude-opus-5-5": (4.00, 5.00, 8.00, 0.20, 20.00),
    "claude-haiku-5-5": (0.10, 0.125, 0.20, 0.01, 0.50),
}
ROOT = os.path.expanduser("~/.claude/projects")
GAP = 180  # seconds


def ts(s):
    return datetime.fromisoformat(s.replace("Z", "+00:00"))


def read(path, acc):
    seen = set()
    for line in open(path):
        try:
            r = json.loads(line)
        except ValueError:
            continue
        if r.get("timestamp"):
            acc["stamps"].append(ts(r["timestamp"]))
        if r.get("type") != "assistant":
            continue
        m = r.get("message") or {}
        if m.get("id") in seen:
            continue
        seen.add(m.get("id"))
        model = m.get("model") or "?"
        if model == "<synthetic>":
            continue
        u = m.get("usage") or {}
        cc = u.get("cache_creation") or {}
        w5 = cc.get("ephemeral_5m_input_tokens")
        w1 = cc.get("ephemeral_1h_input_tokens")
        if w5 is None and w1 is None:  # no split recorded: count it as the 1-hour kind
            w5, w1 = 0, u.get("cache_creation_input_tokens", 0)
        t = acc["tokens"].setdefault(model, [0, 0, 0, 0, 0])
        for i, v in enumerate((u.get("input_tokens", 0), w5 or 0, w1 or 0,
                               u.get("cache_read_input_tokens", 0), u.get("output_tokens", 0))):
            t[i] += v
        acc["turns"] += 1


def main():
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    rows = []
    for arg in sys.argv[1:]:
        tool, ids = arg.split("=", 1)
        acc = {"tokens": {}, "stamps": [], "turns": 0, "subagents": 0, "missing": []}
        for sid in ids.split(","):
            hits = glob.glob(f"{ROOT}/*/{sid}*.jsonl")
            if not hits:
                acc["missing"].append(sid)
                continue
            main_file = hits[0]
            subs = glob.glob(main_file[: -len(".jsonl")] + "/subagents/*.jsonl")
            acc["subagents"] += len(subs)
            for f in [main_file] + subs:
                read(f, acc)
        usd = 0.0
        for model, t in acc["tokens"].items():
            p = PRICES.get(model)
            if not p:
                print(f"  {tool}: no price for model {model}; its tokens are not priced", file=sys.stderr)
                continue
            usd += sum(pi * ti for pi, ti in zip(p, t)) / 1e6
        st = sorted(acc["stamps"])
        wall = (st[-1] - st[0]).total_seconds() / 60 if st else 0
        work = sum(g for g in ((b - a).total_seconds() for a, b in zip(st, st[1:])) if g <= GAP) / 60
        out = sum(t[4] for t in acc["tokens"].values())
        rows.append((tool, usd, work, wall, len(ids.split(",")), acc["subagents"], acc["turns"], out,
                     ",".join(sorted(acc["tokens"])), acc["missing"]))
    print("| Tool | Cost USD | Working min | Wall min | Sessions | Subagents | Turns | Output tokens | Models |")
    print("|:--|--:|--:|--:|--:|--:|--:|--:|:--|")
    for tool, usd, work, wall, n, subs, turns, out, models, missing in rows:
        print(f"| {tool} | {usd:.2f} | {work:.0f} | {wall:.0f} | {n} | {subs} | {turns} | {out/1e3:.0f}k | {models} |"
              + (f" missing: {missing}" if missing else ""))


if __name__ == "__main__":
    main()
