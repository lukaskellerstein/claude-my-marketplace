"""Write the final report of every subagent of this session into one Markdown file each.

usage: python3 -I export_reports.py <subagents dir> <out dir>
"""
import glob
import json
import os
import re
import sys
import time

src, out = sys.argv[1], sys.argv[2]
os.makedirs(out, exist_ok=True)
index = []
for f in sorted(glob.glob(os.path.join(src, '*.jsonl')), key=os.path.getmtime):
    meta_path = f[: -len('.jsonl')] + '.meta.json'
    meta = json.load(open(meta_path)) if os.path.exists(meta_path) else {}
    brief, report, last_text = None, None, None
    for line in open(f):
        try:
            o = json.loads(line)
        except ValueError:
            continue
        m = o.get('message', {})
        c = m.get('content')
        if o.get('type') == 'user' and brief is None:
            if isinstance(c, list):
                c = '\n'.join(x.get('text', '') for x in c if isinstance(x, dict))
            brief = c or ''
        if o.get('type') == 'assistant' and isinstance(c, list):
            for x in c:
                if x.get('type') == 'tool_use' and x.get('name') == 'SubagentHandback':
                    report = x.get('input', {}).get('message', '')
                if x.get('type') == 'text' and x.get('text', '').strip():
                    last_text = x['text']
    stamp = time.strftime('%Y-%m-%d %H:%M', time.localtime(os.path.getmtime(f)))
    desc = meta.get('description', 'agent')
    slug = re.sub(r'[^a-z0-9]+', '-', desc.lower()).strip('-')[:50]
    name = f"{time.strftime('%m%d-%H%M', time.localtime(os.path.getmtime(f)))}-{slug}.md"
    body = report or last_text or '(no report found)'
    with open(os.path.join(out, name), 'w') as w:
        w.write(f"# {desc}\n\n- finished: {stamp}\n- model: {meta.get('model', '?')}\n- transcript: {os.path.basename(f)}\n\n")
        w.write("## Brief\n\n```text\n" + (brief or '').strip() + "\n```\n\n## Report\n\n" + body.strip() + "\n")
    index.append(f"| {stamp} | {desc} | [{name}]({name}) |")
with open(os.path.join(out, 'README.md'), 'w') as w:
    w.write("# Agent reports\n\nThe brief and the final report of every subagent of the measuring session "
            "(blind reviews, drivers, the spex outcome tests).\n\n| Finished | Agent | File |\n|:--|:--|:--|\n")
    w.write('\n'.join(index) + '\n')
print(len(index), 'reports')
