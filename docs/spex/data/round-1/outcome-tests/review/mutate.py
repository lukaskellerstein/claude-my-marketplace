import json, os, re, subprocess, sys
S = os.path.dirname(os.path.abspath(__file__))
X, Y = S + "/X", S + "/Y"
M = [
 ("M1 out of stock shows as in stock",
  [("X", "src/page.ts", 'product.stock >= 1 ? "In stock"', 'product.stock >= 0 ? "In stock"')],
  [("Y", "src/catalog/product.ts", "return stock >= 1", "return stock >= 0")]),
 ("M2 price has no currency",
  [("X", "src/page.ts", "return `${priceCzk} CZK`;", "return `${priceCzk}`;")],
  [("Y", "src/catalog/price.ts", "return `${sign}${groups.join(NBSP)}${NBSP}Kč`;", "return `${sign}${groups.join(NBSP)}`;")]),
 ("M3 groups in a wrong order",
  [("X", "src/catalog.ts", '= ["Green", "Black", "Oolong"', '= ["Black", "Green", "Oolong"')],
  [("Y", "src/catalog/groups.ts",
    "  { code: 'green', heading: 'Green tea', place: 1, unit: 'for 100 g' },\n  { code: 'black', heading: 'Black tea', place: 2, unit: 'for 100 g' },",
    "  { code: 'black', heading: 'Black tea', place: 2, unit: 'for 100 g' },\n  { code: 'green', heading: 'Green tea', place: 1, unit: 'for 100 g' },")]),
 ("M4 photo has no alt text",
  [("X", "src/page.ts", 'alt="${name}">`,', 'alt="">`,')],
  [("Y", "src/web/pages/store-page.ts", 'alt="${product.name}"', 'alt=""')]),
 ("M5 short text is not shown",
  [("X", "src/page.ts", "    `<p data-text>${escapeHtml(product.text)}</p>`,\n", "")],
  [("Y", "src/web/pages/store-page.ts", '<p class="text">${product.shortText}</p>\n', "")]),
 ("M6 out-of-stock product is hidden",
  [("X", "src/page.ts", ".filter((product) => product.group === group)", ".filter((product) => product.group === group && product.stock >= 1)")],
  [("Y", "src/catalog/page-model.ts", ".filter((p) => p.groupCode === group.code)", ".filter((p) => p.groupCode === group.code && p.stock >= 1)")]),
 ("M7 product name is not escaped",
  [("X", "src/page.ts", "const name = escapeHtml(product.name);", "const name = product.name;")],
  [("Y", "src/web/pages/store-page.ts", "<h3>${product.name}</h3>", "<h3>${raw(product.name)}</h3>"),
   ("Y", "src/web/pages/store-page.ts", "import { html } from 'hono/html';", "import { html, raw } from 'hono/html';")]),
 ("M8 products not sorted by name",
  [("X", "src/page.ts", '\n    .sort((a, b) => a.name.localeCompare(b.name, "en"))', "")],
  [("Y", "src/catalog/page-model.ts", "\n      .sort((a, b) => byName.compare(a.name, b.name) || a.id - b.id)", "")]),
 ("M9 the stock count shows",
  [("X", "src/page.ts", "`<p data-stock>${stock}</p>`,", "`<p data-stock>${stock} (${product.stock})</p>`,")],
  [("Y", "src/web/pages/store-page.ts", "${stock.text}</p>", "${stock.text} (${product.stock})</p>")]),
 ("M10 one sample product is missing",
  [("X", "src/datafile.ts", "for (const p of SEED) {", "for (const p of SEED.slice(0, -1)) {")],
  [("Y", "src/db/migrations.ts", "for (const product of products) {", "for (const product of products.slice(0, -1)) {")]),
 ("M11 busy port ends with exit code 0",
  [("X", "src/main.ts", ");\n  process.exitCode = 1;\n}\n\nasync function start", ");\n  process.exitCode = 0;\n}\n\nasync function start")],
  [("Y", "src/main.ts", "server.on('error', (error) => fail(describeStartError(error, config)));",
    "server.on('error', (error) => { console.error(describeStartError(error, config)); closeDatabase(); process.exit(0); });")]),
 ("M12 the real photo is never served",
  [("X", "src/server.ts", "if (!PHOTO_NAME.test(name)) {", "if (true) {")],
  [("Y", "src/web/photo-route.ts", "if (PRODUCT_ID.test(idText)) {", "if (false) {")]),
]
def sh(cmd, cwd):
    p = subprocess.run(cmd, cwd=cwd, shell=True, capture_output=True, text=True, timeout=240)
    return p.returncode, p.stdout + p.stderr
def node_fail(out):
    names = re.findall(r"^\s*✖ (.+?) \(", out, re.M)
    names = [n for n in names if not n.startswith("failing tests")]
    m = re.search(r"ℹ fail (\d+)", out)
    return (int(m.group(1)) if m else -1), list(dict.fromkeys(names))
def pw_fail(out):
    try:
        data = json.loads(out[out.index("{"):])
    except Exception:
        return -1, [out[-300:]]
    bad = []
    def walk(s):
        for sp in s.get("specs", []):
            if not sp.get("ok"): bad.append(sp["title"])
        for c in s.get("suites", []): walk(c)
    for s in data.get("suites", []): walk(s)
    return len(bad), bad
def run_x():
    _, u = sh("node --test 'src/**/*.test.ts' 2>&1", X); _, a = sh("npx playwright test --reporter=json 2>/dev/null", X)
    return node_fail(u), pw_fail(a)
def run_y():
    _, t = sh("npm test 2>&1", Y); return node_fail(t)
def apply(edits):
    saved = {}
    for side, f, old, new in edits:
        p = (X if side == "X" else Y) + "/" + f
        s = open(p).read()
        saved.setdefault(p, s)
        assert s.count(old) == 1, f"{f}: {s.count(old)} matches for {old[:40]!r}"
        open(p, "w").write(s.replace(old, new))
    return saved
def restore(saved):
    for p, s in saved.items(): open(p, "w").write(s)
only = sys.argv[1:]
if not only or "base" in only:
    (xu, xa), yt = run_x(), run_y()
    print(f"BASE  X unit fail {xu[0]} · X acceptance fail {xa[0]} {xa[1][:2]} · Y fail {yt[0]}")
for name, ex, ey in M:
    if only and name.split()[0] not in only: continue
    sv = apply(ex)
    try: xu, xa = run_x()
    finally: restore(sv)
    sv = apply(ey)
    try: yt = run_y()
    finally: restore(sv)
    print(f"\n{name}")
    print(f"  X  unit (developer): {xu[0]} fail · acceptance (separate test writer): {xa[0]} fail  e.g. {(xa[1] or xu[1])[:2]}")
    print(f"  Y  all script tests: {yt[0]} fail  e.g. {yt[1][:2]}")
