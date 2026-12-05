#!/usr/bin/env python3
"""calls.py — what the agents of a Claude Code session did, call by call.

    calls.py [--list] [--plugin <text>] <name>=<session id> ...

It reads each session under ~/.claude/projects/*/<session id>.jsonl and its subagents
(<session id>/subagents/*.jsonl). For each agent role it counts the tool calls, and
three kinds of call that are not work on the spec:

  plugin   the call reads a file of the spex plugin itself: a skill part, a schema, a
           fixture, the README, the source, or the bundled script as text. A call that
           only runs the script (`node …/scripts/spex.mjs <command>`) does not count.
  probe    the call tries something out: a scratch folder, `node -e`, `mktemp`.
  red      the call is `spex run … --expect fail`, one red proof.

`--list` prints every plugin read. `--plugin` is the text that marks a path of the
plugin (default: `plugins/spex`; with an installed plugin, the folder name in the cache).

The baseline of 2026-12-01 (spex 3.1.0, spec 001), to compare a new run with:

    calls.py plan=e9de4760-f054-4f43-a616-334886fb6039 implement=0cfe1baf-729a-453e-a55d-84eeeb9fe7d6 \
             review1=b53f5258-d1f6-4e8b-a36e-2a161a462f8a review2=6b3b9ac8-3247-4790-bdfc-483167f6aabe

    plan agents (analyst, decider, planner, test analyst): 157 calls, 56 plugin, 27 probes
    developers, test developers, testers, reviewers: 318 calls, 0 plugin
    red proofs: 55 calls (49 by test developers, 6 by the main session)
"""
import glob
import json
import os
import re
import sys

ROOT = os.path.expanduser("~/.claude/projects")
PROBE = re.compile(r"spexprobe|spexplan|probe|mktemp|node -e|node --input-type")


def size(content):
    if isinstance(content, str):
        return len(content)
    return sum(len(x.get("text", "")) if isinstance(x, dict) else len(str(x)) for x in (content or []))


def kind(call, marker):
    """plugin, probe, red or work, from the command or the path of one tool call."""
    i = call.get("input", {})
    text = i.get("command", "") or i.get("file_path", "") or ""
    if "--expect fail" in text:
        return "red", text
    rest = re.sub(r"\S*" + re.escape(marker) + r"/scripts/spex\.mjs", "SPEX", text)
    if marker in rest or "CLAUDE_PLUGIN_ROOT" in rest:
        return "plugin", rest
    if PROBE.search(rest):
        return "probe", rest
    return "work", rest


def main():
    args = sys.argv[1:]
    show = "--list" in args
    marker = "plugins/spex"
    if "--plugin" in args:
        marker = args[args.index("--plugin") + 1]
        del args[args.index("--plugin"):args.index("--plugin") + 2]
    sessions = [a.split("=") for a in args if "=" in a]
    if not sessions:
        sys.exit(__doc__)
    grand = {}
    for name, sid in sessions:
        hits = glob.glob(f"{ROOT}/*/{sid}.jsonl")
        if not hits:
            print(f"\n{name}: no transcript for {sid}")
            continue
        main_file = hits[0]
        roles, reads = {}, []
        for f in [main_file] + sorted(glob.glob(main_file[:-6] + "/subagents/*.jsonl"), key=os.path.getmtime):
            role = "main"
            meta = f[:-6] + ".meta.json"
            if f != main_file:
                role = (json.load(open(meta)).get("agentType") if os.path.exists(meta) else None) or "agent"
                role = role.replace("spex:", "")
            r = roles.setdefault(role, {"agents": 0, "calls": 0, "plugin": 0, "probe": 0, "red": 0, "plugin_chars": 0})
            r["agents"] += 1
            pending = {}
            for line in open(f):
                rec = json.loads(line)
                content = rec.get("message", {}).get("content")
                if rec.get("type") == "assistant":
                    for c in content or []:
                        if c.get("type") != "tool_use":
                            continue
                        k, text = kind(c, marker)
                        r["calls"] += 1
                        if k != "work":
                            r[k] += 1
                        if k == "plugin":
                            pending[c["id"]] = True
                            reads.append(f"   [{role}] " + text.replace("\n", " ")[:200])
                elif rec.get("type") == "user" and isinstance(content, list):
                    for c in content:
                        if c.get("type") == "tool_result" and c.get("tool_use_id") in pending:
                            r["plugin_chars"] += size(c.get("content"))
        print(f"\n{name}")
        for role, r in roles.items():
            print(f"  {role:15} x{r['agents']:<2} calls {r['calls']:3} · plugin {r['plugin']:3} (about {r['plugin_chars'] / 4000:3.0f}k tokens) · probes {r['probe']:3} · red proofs {r['red']:3}")
            g = grand.setdefault(role, {"calls": 0, "plugin": 0, "probe": 0, "red": 0})
            for k in g:
                g[k] += r[k]
        if show:
            print("\n".join(reads))
    print("\nALL")
    for role, g in grand.items():
        print(f"  {role:15} calls {g['calls']:3} · plugin {g['plugin']:3} · probes {g['probe']:3} · red proofs {g['red']:3}")


if __name__ == "__main__":
    main()
