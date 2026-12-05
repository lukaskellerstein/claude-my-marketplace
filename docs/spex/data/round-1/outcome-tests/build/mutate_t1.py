"""The same 12 breaks as judge/mutate.py, placed in the code of test 1 (developers wrote the tests)."""
import os, re, subprocess, sys

T1 = os.path.dirname(os.path.abspath(__file__)) + "/t1"
M11 = sys.argv[1:3] if len(sys.argv) >= 3 else None  # old and new text for src/main.ts, given on the command line
M = [
    ("M1 out of stock shows as in stock", [("src/page.ts", "const inStock = product.stock >= 1;", "const inStock = product.stock >= 0;")]),
    ("M2 price has no currency", [("src/page.ts", "return `${priceCzk} CZK`;", "return `${priceCzk}`;")]),
    ("M3 groups in a wrong order", [("src/catalog.ts", '  "Green",\n  "Black",', '  "Black",\n  "Green",')]),
    ("M4 photo has no alt text", [("src/page.ts", ' alt="${name}" width=', ' alt="" width=')]),
    ("M5 short text is not shown", [("src/page.ts", "    `<p data-text>${escapeHtml(product.text)}</p>`,\n", "")]),
    ("M6 out-of-stock product is hidden", [("src/page.ts", ".filter((product) => product.group === group)", ".filter((product) => product.group === group && product.stock >= 1)")]),
    ("M7 product name is not escaped", [("src/page.ts", "const name = escapeHtml(product.name);", "const name = product.name;")]),
    ("M8 products not sorted by name", [("src/page.ts", '\n    .sort((a, b) => a.name.localeCompare(b.name, "en"))', "")]),
    ("M9 the stock count shows", [("src/page.ts", '>${inStock ? "In stock" : "Out of stock"}</p>`,', '>${inStock ? "In stock" : "Out of stock"} (${product.stock})</p>`,')]),
    ("M10 one sample product is missing", [("src/datafile.ts", "for (const product of SEED) {", "for (const product of SEED.slice(0, -1)) {")]),
    ("M11 busy port ends with exit code 0", [("src/main.ts", M11[0], M11[1])] if M11 else None),
    ("M12 the real photo is never served", [("src/server.ts", "const photo = PHOTO_NAME.test(name) ?", "const photo = false ?")]),
]


def run():
    p = subprocess.run("node --test 'src/**/*.test.ts' 2>&1", cwd=T1, shell=True, capture_output=True, text=True, timeout=600)
    out = p.stdout
    m = re.search(r"ℹ fail (\d+)", out)
    t = re.search(r"ℹ tests (\d+)", out)
    names = [n for n in dict.fromkeys(re.findall(r"^\s*✖ (.+?) \(", out, re.M)) if not n.startswith("failing tests")]
    return (int(t.group(1)) if t else -1), (int(m.group(1)) if m else -1), names


tests, fail, _ = run()
print(f"BASE  {tests} tests · {fail} fail")
caught = 0
for name, edits in M:
    if edits is None:
        print(f"\n{name}\n  skipped: no text given for src/main.ts")
        continue
    saved = {}
    try:
        for f, old, new in edits:
            p = T1 + "/" + f
            s = open(p).read()
            saved.setdefault(p, s)
            assert s.count(old) == 1, f"{f}: {s.count(old)} matches for {old[:50]!r}"
            open(p, "w").write(s.replace(old, new))
        tests, fail, names = run()
    finally:
        for p, s in saved.items():
            open(p, "w").write(s)
    caught += fail > 0
    print(f"\n{name}\n  {fail} of {tests} tests fail  e.g. {names[:2]}")
print(f"\ncaught: {caught} of {sum(1 for _, e in M if e is not None)}")
tests, fail, _ = run()
print(f"BASE again  {tests} tests · {fail} fail")
