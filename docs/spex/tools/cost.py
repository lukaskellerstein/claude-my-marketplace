#!/usr/bin/env python3
"""cost.py — count tokens, agents, time and cost of Claude Code sessions from their transcripts.

    cost.py <name>=<session id>[=<usd from the CLI>] ...

It finds each session under ~/.claude/projects/*/<session id>.jsonl and adds its
subagents (<session id>/subagents/*.jsonl). For each session it prints the agents
by role, fresh input (cache writes), cache reads, output tokens, the share of
output that is visible (text and tool input; the rest is thinking), wall time and
the longest pause.

Cost: the USD you pass is the CLI's own number (`total_cost_usd` of the last JSON
of that session; it is cumulative). Without it, the cost is an estimate from the
prices fitted on 2026-12-01 over 11 sessions on Opus 5.5 (error up to 0.29 USD
per session): cache write 4.37, cache read 0.23, output 22.65 USD per million.

Example (the baseline of 2026-12-01):
    cost.py plan=e9de4760-f054-4f43-a616-334886fb6039=9.53 implement=0cfe1baf-729a-453e-a55d-84eeeb9fe7d6=10.27
"""
import glob
import json
import os
import sys
from datetime import datetime

PRICE = {"write": 4.37, "read": 0.23, "out": 22.65}  # USD per million tokens, fitted
ROOT = os.path.expanduser("~/.claude/projects")


def ts(s):
    return datetime.fromisoformat(s.replace("Z", "+00:00"))


def read(path):
    """Tokens of one transcript. A message id is counted once: a turn is split over several lines."""
    seen, u, visible, stamps, turns = set(), {"write": 0, "read": 0, "out": 0}, 0, [], 0
    for line in open(path):
        r = json.loads(line)
        if r.get("timestamp"):
            stamps.append(ts(r["timestamp"]))
        if r.get("type") != "assistant":
            continue
        m = r["message"]
        for c in m.get("content", []):
            if c.get("type") == "text":
                visible += len(c["text"])
            elif c.get("type") == "tool_use":
                visible += len(json.dumps(c["input"]))
        if m.get("id") in seen:
            continue
        seen.add(m.get("id"))
        x = m.get("usage", {})
        turns += 1
        u["write"] += x.get("cache_creation_input_tokens", 0) + x.get("input_tokens", 0)
        u["read"] += x.get("cache_read_input_tokens", 0)
        u["out"] += x.get("output_tokens", 0)
    return u, visible // 4, stamps, turns


def usd(u):
    return sum(PRICE[k] * u[k] / 1e6 for k in PRICE)


def main():
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    total, total_usd = {"write": 0, "read": 0, "out": 0}, 0.0
    for arg in sys.argv[1:]:
        name, sid, *rest = arg.split("=")
        hits = glob.glob(f"{ROOT}/*/{sid}.jsonl")
        if not hits:
            print(f"{name}: no transcript for {sid}")
            continue
        main_file = hits[0]
        subs = sorted(glob.glob(main_file[: -len(".jsonl")] + "/subagents/*.jsonl"))
        sess, stamps, roles = {"write": 0, "read": 0, "out": 0}, [], {}
        for f in [main_file] + subs:
            u, vis, st, turns = read(f)
            stamps += st
            role = "main"
            meta = f[: -len(".jsonl")] + ".meta.json"
            if f != main_file and os.path.exists(meta):
                role = (json.load(open(meta)).get("agentType") or "agent").replace("spex:", "")
            a = roles.setdefault(role, [0, {"write": 0, "read": 0, "out": 0}, 0, 0])
            a[0] += 1
            a[2] += vis
            a[3] += turns
            for k in u:
                a[1][k] += u[k]
                sess[k] += u[k]
        stamps.sort()
        wall = (stamps[-1] - stamps[0]).total_seconds() / 60 if stamps else 0
        pause = max(((b - a).total_seconds() for a, b in zip(stamps, stamps[1:])), default=0) / 60
        cost = float(rest[0]) if rest else usd(sess)
        total_usd += cost
        for k in total:
            total[k] += sess[k]
        print(f"\n{name}: {cost:.2f} USD{'' if rest else ' (estimate)'} · {len(subs)} subagents · wall {wall:.1f} min · longest pause {pause:.1f} min")
        print(f"  fresh input {sess['write']/1e3:.0f}k · cache read {sess['read']/1e6:.2f}M · output {sess['out']/1e3:.0f}k")
        for role, (n, u, vis, turns) in roles.items():
            print(f"  {role:16} x{n:<2} ~{usd(u):5.2f} USD · out {u['out']/1e3:4.0f}k (visible ~{vis/1e3:3.0f}k) · fresh {u['write']/1e3:4.0f}k · read {u['read']/1e6:5.2f}M · turns {turns}")
    print(f"\nTOTAL: {total_usd:.2f} USD · fresh input {total['write']/1e3:.0f}k · cache read {total['read']/1e6:.2f}M · output {total['out']/1e3:.0f}k")
    print(f"  by kind (estimate): cache write {PRICE['write']*total['write']/1e6:.2f} · cache read {PRICE['read']*total['read']/1e6:.2f} · output {PRICE['out']*total['out']/1e6:.2f} USD")


if __name__ == "__main__":
    main()
