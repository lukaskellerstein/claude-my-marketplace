import fs from "node:fs";
const E = new URL("..", import.meta.url).pathname;
const { chromium, request } = (await import("../../../clean/web/node_modules/playwright/index.mjs"));
const base = "http://localhost:4786";
const log = { 1: [], 2: [] };
const say = (n, s) => { log[n].push(s); console.log(n, s); };
const ctx = () => request.newContext({ baseURL: base + "/api/", extraHTTPHeaders: { Origin: base } });
async function call(c, n, method, path, data) {
  const r = await c.fetch(path, { method, data });
  const text = await r.text();
  if (n) say(n, `${method} /api/${path} ${data ? JSON.stringify(data) : ""} -> ${r.status()} ${text.slice(0, 400)}`);
  return { status: r.status(), body: text ? (() => { try { return JSON.parse(text); } catch { return text; } })() : null };
}
const pass = "Repro-Passw0rd-1";
const dir = await ctx();
await call(dir, 0, "POST", "identity/login", { email: "dir@example.org", password: pass });
console.log((await call(dir, 0, "POST", "identity/accounts", { name: "Office", email: "office@example.org", password: pass, role: "office" })).status);
const office = await ctx();
console.log((await call(office, 0, "POST", "identity/login", { email: "office@example.org", password: pass })).status);

const pub = await ctx();
const courses = (await call(pub, 0, "GET", "school/public/courses")).body;
const course = courses.find((c) => c.name_en === "Music theory 1");
const email = "repro.fourth@example.org";
await call(pub, 1, "POST", "school/public/apply", { parent_name: "Ctvrty Rodic", email, phone: "600000001", language: "cs", first_name: "Anna", last_name: "Ctvrta", birth_date: "2019-05-01", course_id: course.id, privacy: true });
const app = (await call(office, 0, "GET", "school/applications")).body.find((a) => a.student === "Anna Ctvrta");
const years = (await call(office, 0, "GET", "school/setup/years")).body;
const term = years.flatMap((y) => y.terms).find((t) => t.end >= new Date().toISOString().slice(0, 10));
const slots = (await call(office, 0, "GET", `school/slots?term_id=${term.id}`)).body;
const slot = slots.find((s) => s.course_cs === app.course_cs);
if (!slot) throw new Error("no slot " + JSON.stringify(slots.slice(0, 3)));
await call(office, 1, "POST", `school/applications/${app.id}/offer`, { student_id: app.student_id, slot_id: slot.id });

const browser = await chromium.launch();
// CON-1: office screen
const s = await browser.newPage({ viewport: { width: 1100, height: 900 } });
await s.goto(base + "/");
await s.locator('input[name=email]').fill("office@example.org");
await s.locator('input[name=password]').fill(pass);
await s.locator('form button').click();
await s.getByRole("link", { name: "Přihlášky" }).click();
await s.getByRole("row", { name: /Anna Ctvrta/ }).getByRole("button", { name: "Otevřít" }).click();
say(1, "office row: " + (await s.getByRole("row", { name: /Anna Ctvrta/ }).innerText()).replace(/\s+/g, " "));
const form = s.locator("form").filter({ has: s.getByRole("button", { name: "Pozvat" }) });
await form.locator("select[name=teacher_id]").selectOption({ index: 1 });
await form.locator("select[name=room_id]").selectOption({ index: 1 });
await form.locator("input[name=date]").fill("2026-12-10");
await form.locator("input[name=start]").fill("15:00");
const resp = s.waitForResponse((r) => r.url().includes("/trial"));
await form.getByRole("button", { name: "Pozvat" }).click();
const r = await resp;
say(1, `browser POST ${new URL(r.url()).pathname} -> ${r.status()} ${await r.text()}`);
say(1, "text the office reads: " + (await form.getByRole("alert").innerText()));
await form.screenshot({ path: E + "CON-1.png" });

// CON-2: parent saves contacts
const students = async () => {
  const list = (await call(office, 0, "GET", "school/families")).body;
  const f = list.find((x) => JSON.stringify(x).includes("Ctvrta"));
  return (await call(office, 0, "GET", `school/families/${f.id}`)).body.students.map((x) => ({ name: x.first_name, photo_consent: x.photo_consent }));
};
say(2, "before, office reads: " + JSON.stringify(await students()));
await call(pub, 2, "POST", "identity/parent/link", { email });
let token;
for (let i = 0; i < 60 && !token; i++) {
  await new Promise((f) => setTimeout(f, 1000));
  for (const name of fs.existsSync(E + "stack/outbox/email") ? fs.readdirSync(E + "stack/outbox/email") : []) {
    const raw = fs.readFileSync(E + "stack/outbox/email/" + name, "utf8");
    const text = raw.replace(/=\r?\n/g, "") + raw.split(/\r?\n\r?\n/).slice(1).map((p) => Buffer.from(p, "base64").toString()).join("");
    const m = raw.includes(email) && text.match(/\/parent\/enter#([A-Za-z0-9_\-.]+)/);
    if (m) token = m[1];
  }
  if (!token && i % 20 === 19) await call(pub, 0, "POST", "identity/parent/link", { email });
}
if (!token) throw new Error("no sign-in link");
const p = await browser.newPage({ viewport: { width: 900, height: 800 } });
await p.goto(base + "/parent/enter#" + token);
await p.locator("main button", { hasText: /Přihlásit|Vstoupit|Pokračovat|Sign/ }).first().click();
const phone = p.locator('input[name^="phone:"]').first();
await phone.waitFor();
say(2, `parent home: photo checkbox checked = ${await p.locator('input[name^="photo:"]').first().isChecked()} (never answered); only the phone is changed`);
await phone.fill("600999999");
const put = p.waitForRequest((q) => q.method() === "PUT" && q.url().endsWith("school/my/family"));
await p.getByRole("button", { name: "Uložit" }).click();
const q = await put;
say(2, "browser PUT /api/school/my/family body " + q.postData() + " -> " + (await q.response()).status());
say(2, "after, office reads: " + JSON.stringify(await students()));
await s.getByRole("link", { name: "Rodiny" }).click();
await s.getByRole("row", { name: /Ctvrta/ }).getByRole("button", { name: "Otevřít" }).click();
const row = s.getByRole("row", { name: /Anna/ }).first();
await row.waitFor();
say(2, "office screen Rodiny, student row: " + (await row.innerText()).replace(/\s+/g, " "));
await s.screenshot({ path: E + "CON-2.png", fullPage: true });
await browser.close();
const cmd = "command: node evidence/defects/stack/repro.mjs (own stack on http://localhost:4786, sample data)\n\n";
fs.writeFileSync(E + "CON-1.txt", cmd + log[1].join("\n") + "\n\nWrong: staff are shown the parent text 'Na tuto nabídku už nelze odpovědět.' instead of staff.error.wrong_state 'V tomto stavu to udělat nejde.'\n");
fs.writeFileSync(E + "CON-2.txt", cmd + log[2].join("\n") + "\n\nWrong: the parent never answered the photo question, yet changing a phone number stored photo_consent=false, shown to the office as a refusal.\n");
