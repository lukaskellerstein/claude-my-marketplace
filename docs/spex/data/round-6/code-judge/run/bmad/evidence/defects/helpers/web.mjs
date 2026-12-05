// Drives the running product's built web app; every /api call is answered here, so no product data is touched.
import { chromium } from "/Users/lukaskellerstein/.npm/_npx/86170c4cd1c5da32/node_modules/playwright/index.mjs";
const BASE = "http://127.0.0.1:4714";
const D = new URL("..", import.meta.url).pathname;
const which = process.argv[2];
const browser = await chromium.launch();
const range = (n, f) => Array.from({ length: n }, (_, i) => f(i));
const me = { id: "u", role: "office", name: "Office", email: "o@example.com", family_id: null, language: null };

async function open(path, answer) {
  const page = await browser.newPage();
  await page.route("**/api/**", async (route) => {
    const url = new URL(route.request().url());
    const body = url.pathname === "/api/identity/me" ? me : answer(url);
    await route.fulfill({ status: 200, contentType: "application/json", body: JSON.stringify(body ?? {}) });
  });
  const cdp = await page.context().newCDPSession(page);
  await cdp.send("Performance.enable");
  const t0 = Date.now();
  await page.goto(BASE + path, { timeout: 300000 });
  return { page, cdp, t0 };
}
async function measure(path, answer, done) {
  const { page, cdp, t0 } = await open(path, answer);
  await page.waitForFunction(done.fn, done.arg, { timeout: 300000, polling: 20 });
  await page.evaluate(() => new Promise((r) => requestAnimationFrame(() => setTimeout(r, 0))));
  const wall = Date.now() - t0;
  await cdp.send("HeapProfiler.collectGarbage");
  const m = Object.fromEntries((await cdp.send("Performance.getMetrics")).metrics.map((x) => [x.name, x.value]));
  const options = await page.evaluate(() => document.querySelectorAll("option").length);
  await page.close();
  return { wall_ms: wall, main_thread_ms: Math.round(m.TaskDuration * 1000), heap_MB: +(m.JSHeapUsedSize / 1e6).toFixed(1), dom_nodes: m.Nodes, options };
}
const median = async (n, f) => {
  const runs = [];
  for (let i = 0; i < n; i++) runs.push(await f());
  runs.sort((a, b) => a.main_thread_ms - b.main_thread_ms);
  return runs[Math.floor(n / 2)];
};

if (which === "web1") {
  const run = (students, concerts, entries) => {
    const opts = {
      halls: [{ id: "h", name: "Hall", building: "Main" }],
      teachers: range(10, (i) => ({ id: "t" + i, name: "Teacher " + i })),
      students: range(students, (i) => ({ id: "s" + i, name: "Student " + i, family_name: "Family " + i, photo_consent: true, teacher_ids: ["t0"] })),
    };
    const all = range(concerts, (c) => ({ id: "c" + c, title: "Concert " + c, date: "2027-03-01", start: "18:00", minutes: 120, room: "Hall", building: "Main", status: "planned", started: false, cancelled_lessons: [],
      items: range(entries, (e) => ({ student_name: "Student", piece: "Piece", teacher_name: "Teacher", photo_consent: true, student_id: "s" + (e % Math.max(students, 1)), teacher_id: "t0" })) }));
    return measure("/office/concerts", (u) => (u.pathname.endsWith("/options") ? opts : all), {
      fn: ([c, students]) => document.querySelectorAll("section.card").length === c && document.querySelectorAll("option").length >= students && document.querySelector("form.wide") && (c > 0 || document.querySelector("p.muted")),
      arg: [concerts, students],
    });
  };
  for (const [label, s, c, e] of [["empty (baseline)", 0, 0, 0], ["small: 30 students, 1 concert x 2 entries", 30, 1, 2], ["finding example: 300 students, 10 x 20", 300, 10, 20], ["100x small: 3000 students, 10 x 20 entries", 3000, 10, 20]])
    console.log(label, JSON.stringify(await median(label.startsWith("100x") ? 3 : 5, () => run(s, c, e))));
  const { page } = await open("/office/concerts", (u) => u.pathname.endsWith("/options")
    ? { halls: [], teachers: [{ id: "t0", name: "T" }], students: range(300, (i) => ({ id: "s" + i, name: "S" + i, family_name: "F", photo_consent: true, teacher_ids: [] })) }
    : range(10, (c) => ({ id: "c" + c, title: "Concert " + c, date: "2027-03-01", start: "18:00", minutes: 120, room: "H", building: "M", status: "planned", started: false, cancelled_lessons: [], items: range(20, () => ({ student_name: "S", piece: "P", teacher_name: "T", student_id: "s0", teacher_id: "t0" })) })));
  await page.waitForFunction(() => document.querySelectorAll("section.card").length === 10);
  console.log("closed <details>:", await page.locator("details:not([open])").count(), "open:", await page.locator("details[open]").count(), "options inside closed details:", await page.locator("details:not([open]) option").count());
}

if (which === "web2") {
  const run = (invoices, rows) => {
    const inv = range(invoices, (i) => ({ id: "i" + i, number: "2026" + i, family_id: "f", family_name: "Family " + i, state: "unpaid", outstanding: "4500", total: 4500, paid: "0" }));
    const bank = range(rows, (i) => ({ id: "r" + i, date: "2026-10-01", amount: "100", currency: "CZK", variable_symbol: "1", account_name: "Acc " + i, message: "", state: "unmatched", note: null, assignable: true, invoice_id: null, invoice_number: null }));
    return measure("/office/bank", (u) => (u.pathname.endsWith("/invoices") ? inv : u.pathname.endsWith("/bank/rows") ? bank : { since: null }), {
      fn: ([r, i]) => document.querySelectorAll("section.card").length === r && document.querySelectorAll("option").length === r * (i + 1) && (r > 0 || document.querySelector("p.muted")),
      arg: [rows, invoices],
    });
  };
  for (const [label, i, r] of [["empty (baseline)", 0, 0], ["small: 5 unpaid, 1 row", 5, 1], ["100x small: 500 unpaid, 100 rows", 500, 100], ["30 unpaid, 6 rows", 30, 6], ["100x of that: 3000 unpaid, 600 rows", 3000, 600]]) {
    try { console.log(label, JSON.stringify(await median(label.startsWith("100x of") ? 1 : 5, () => run(i, r)))); }
    catch (e) { console.log(label, "FAILED:", e.message.split("\n")[0]); }
  }
}

if (which === "web3") {
  // Server as services/messages/app/api.py:194-210: newest first, offset, PAGE = 50, more.
  const msg = (n) => ({ id: "m" + n, channel: "email", kind: "announcement", name: "Msg " + n, address: "a@example.com", subject: "S" + n, body: "b", status: "sent", queued_at: new Date(Date.UTC(2026, 0, 1) + n * 60000).toISOString(), sent_at: null });
  let store = range(600, (i) => msg(600 - i)); // newest first
  const requests = [];
  const { page } = await open("/office/sent", (u) => {
    const offset = Number(u.searchParams.get("offset"));
    const items = store.slice(offset, offset + 50);
    requests.push(`offset=${offset} -> ${items.at(0)?.name}..${items.at(-1)?.name}`);
    return { items, more: store.length > offset + 50 };
  });
  const cards = page.locator("section.card");
  const button = page.getByRole("button", { name: /Starší zprávy|Older messages/ });
  await cards.nth(49).waitFor();
  for (let n = 100; n <= 200; n += 50) { await button.click(); await cards.nth(n - 1).waitFor(); }
  console.log("shown after 3 presses:", await cards.count());
  store = [...range(100, (i) => msg(700 - i)), ...store];
  console.log("-- 100 new messages queued (Msg 601..700); store now", store.length);
  for (let k = 1; k <= 5; k++) {
    await button.click();
    await page.waitForTimeout(500);
    console.log(`press ${k}: shown=${await cards.count()} button visible=${await button.isVisible()} enabled=${await button.isEnabled()} last request ${requests.at(-1)}`);
  }
  console.log("oldest shown:", await cards.last().locator("h3").innerText(), "| oldest in store: Msg 1");
  await button.scrollIntoViewIfNeeded();
  await page.screenshot({ path: D + "WEB-3.png" });
}
await browser.close();
