const { createRequire } = require('module');
const req = createRequire(process.argv[2] + '/package.json');
const { chromium } = req('@playwright/test');
const fs = require('fs'), path = require('path');
const D = process.argv[3], B = 'http://127.0.0.1:4731';
const only = (process.argv[4] || '1,2,3,4,5,6,7,8').split(',');
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
let log = [];
const out = (...a) => { const s = a.map((x) => typeof x === 'string' ? x : JSON.stringify(x)).join(' '); log.push(s); console.log(s); };
(async () => {
  const browser = await chromium.launch();
  const office = await browser.newContext({ baseURL: B, viewport: { width: 1400, height: 900 } });
  const api = async (ctx, method, p, data) => {
    const r = await ctx.request.fetch(`${B}/api/${p}`, { method, data });
    const t = await r.text(); let j; try { j = JSON.parse(t); } catch { j = t; }
    if (!r.ok()) out(`  (api ${method} ${p} -> ${r.status()} ${t.slice(0, 300)})`);
    return j;
  };
  await api(office, 'POST', 'identity/login', { email: 'dir@example.org', password: 'director-pass-123' });
  const page = await office.newPage();
  const posts = [];
  page.on('request', (r) => { if (r.method() !== 'GET') posts.push(`${r.method()} ${r.url().replace(B, '')} ${r.postData() || ''}`.slice(0, 300)); });
  page.on('pageerror', (e) => out('  page error (uncaught):', e.message));

  async function parent(email) {
    const dir = path.join(D, 'stack-web/outbox/email');
    const seen = new Set(fs.existsSync(dir) ? fs.readdirSync(dir) : []);
    const ctx = await browser.newContext({ baseURL: B });
    let token;
    for (let i = 0; i < 20 && !token; i++) {
      if (i % 5 === 0) await api(ctx, 'POST', 'identity/parent/link', { email });
      await sleep(1000);
      for (const f of fs.existsSync(dir) ? fs.readdirSync(dir) : []) {
        if (seen.has(f)) continue;
        let t = fs.readFileSync(path.join(dir, f), 'utf8');
        if (!t.includes(email)) continue;
        t = t.replace(/=\r?\n/g, '');
        const m = t.match(/parent\/enter#([A-Za-z0-9_\-]+)/);
        if (m) token = m[1];
        else if (t.includes('base64')) { const b = Buffer.from(t.split(/\r?\n\r?\n/).slice(1).join(''), 'base64').toString(); token = (b.match(/parent\/enter#([A-Za-z0-9_\-]+)/) || [])[1]; }
      }
    }
    if (!token) throw new Error('no link for ' + email);
    return { ctx, link: `${B}/parent/enter#${token}` };
  }
  const run = async (n, fn) => {
    if (!only.includes(String(n))) return;
    log = []; posts.length = 0;
    out(`WEB-${n}: browser run (Playwright, headless Chromium) against an own copy of the product on ${B} (same images, sample data). Script: stack-web/repro.cjs`);
    try { await fn(); } catch (e) { out('SCRIPT ERROR', e.stack); }
    fs.writeFileSync(path.join(D, `WEB-${n}.txt`), log.join('\n') + '\n');
  };

  await run(1, async () => {
    const email = 'null-consent@example.org';
    const made = await api(office, 'POST', 'school/families', { name: 'Nullova', language: 'cs', parents: [{ name: 'Nula Nullova', email, phone: '111' }], students: [{ first_name: 'Eva', last_name: 'Nullova', birth_date: '2016-05-05', photo_consent: null }] });
    const get = async () => (await api(office, 'GET', `school/families/${made.id}`));
    out('before: GET school/families/{id} students:', (await get()).students.map((s) => ({ name: s.first_name, photo_consent: s.photo_consent })));
    const p = await parent(email);
    const pg = await p.ctx.newPage();
    await pg.goto(p.link); await pg.getByRole('button', { name: 'Přihlásit se' }).click();
    await pg.getByRole('heading', { name: 'Naše rodina' }).waitFor();
    pg.on('request', (r) => { if (r.method() === 'PUT') out('parent sends: PUT', r.url().replace(B, ''), r.postData()); });
    await pg.getByLabel(/Telefon|telefon/).first().fill('222');
    out('parent changes only the phone number and presses Save; the photo box is not touched');
    await pg.getByRole('button', { name: 'Uložit' }).click(); await sleep(1500);
    out('after: GET school/families/{id} students:', (await get()).students.map((s) => ({ name: s.first_name, photo_consent: s.photo_consent })));
    await page.goto(`${B}/families`); await sleep(1500);
    const open = page.locator('tr', { hasText: 'Nullova' }).getByRole('button');
    if (await open.count()) { await open.first().click(); await sleep(1000); }
    const lines = (await page.locator('main, body').first().innerText()).split('\n').filter((l) => /Eva|foto|Foto|Nullova/.test(l));
    out('staff Families screen lines:', lines);
    await page.screenshot({ path: path.join(D, 'WEB-1.png'), fullPage: false });
    out('WHY WRONG: the parent never answered the photo question, yet saving a phone number stored photo_consent=false (a refusal).');
  });

  await run(3, async () => {
    const p = await parent('family1@families.example');
    const pg = await p.ctx.newPage();
    await pg.goto(p.link); await pg.getByRole('button', { name: /Přihlásit se|Sign me in/ }).click();
    await pg.locator('nav a').first().waitFor();
    await pg.locator('nav a[href="/parent/invoices"]').click(); await sleep(1000);
    out('signed in, clicked the nav link:', pg.url(), 'h1 =', await pg.locator('h1').first().innerText());
    await pg.reload(); await sleep(2500);
    out('after reload:', pg.url(), 'h1 =', await pg.locator('h1').first().innerText());
    await pg.goto(`${B}/parent/lessons`); await sleep(2500);
    out('direct open of /parent/lessons ->', pg.url(), 'h1 =', await pg.locator('h1').first().innerText());
    out('WHY WRONG: the signed-in parent asked for invoices / lessons and was moved to the start page /parent.');
  });

  await run(4, async () => {
    const p = await parent('family34@families.example');
    const pg = await p.ctx.newPage();
    await pg.goto(p.link);
    out('fresh browser, localStorage language =', await pg.evaluate(() => localStorage.getItem('language')));
    await pg.getByRole('button', { name: /Přihlásit se|Sign me in/ }).click();
    await pg.locator('nav a').first().waitFor(); await sleep(2000);
    const me = await api(p.ctx, 'GET', 'identity/me');
    out('account language from identity/me =', me.language);
    const show = async (when) => out(when, 'main lang =', await pg.locator('main').getAttribute('lang'), '| h1 =', await pg.locator('h1').first().innerText(), '| nav =', (await pg.locator('nav').innerText()).replace(/\n/g, ' '));
    await show('after the enter button:');
    await pg.screenshot({ path: path.join(D, 'WEB-4.png') });
    await pg.reload(); await sleep(2500);
    await show('after a reload:');
    out('WHY WRONG: the family language is en, but right after sign-in the whole parent area is Czech.');
  });

  await run(5, async () => {
    const list = async () => (await api(office, 'GET', 'school/setup/years')).map((y) => y.name);
    if (!(await list()).includes('2025/26'))
      await api(office, 'POST', 'school/setup/years', { name: '2025/26', term1_start: '2025-09-01', term1_end: '2026-01-31', term2_start: '2026-02-01', term2_end: '2026-06-30' });
    out('years returned by GET school/setup/years:', await list(), '(today is', new Date().toISOString().slice(0, 10) + ', current is 2026/27 term 1, which holds the sample timetable)');
    await page.goto(`${B}/timetable`); await sleep(3500);
    const sel = page.locator('label', { hasText: 'Pololetí' }).last().locator('select');
    out('preselected term on Rozvrh:', await sel.evaluate((s) => s.options[s.selectedIndex].text));
    const groupSel = page.locator('select[name="slot_id"]');
    out('options of "add student to group":', await groupSel.evaluate((s) => [...s.options].map((o) => o.text)));
    out('places table under the select:', (await page.locator('main table, table').last().innerText().catch(() => '(no table)')).slice(0, 200) , '| empty text count:', await page.getByText('Nic tu není').count());
    await page.screenshot({ path: path.join(D, 'WEB-5.png'), fullPage: true });
    const cur = await sel.evaluate((s) => [...s.options].find((o) => o.text === '2026/27, 1. pololetí').value);
    await sel.selectOption(cur); await sleep(2000);
    out('after choosing 2026/27 term 1 by hand, group options:', (await groupSel.evaluate((s) => [...s.options].map((o) => o.text))).slice(0, 5));
    out('WHY WRONG: the screen opens on a term that ended months ago (the oldest), not on the running term.');
  });

  await run(6, async () => {
    const students = await api(office, 'GET', 'billing/students');
    const items = await api(office, 'GET', 'billing/instruments');
    const terms = await api(office, 'GET', 'billing/terms');
    const term = terms.find((t) => t.year_name === '2026/27' && t.number === 1);
    const free = items.find((i) => !i.rental && !i.in_repair);
    const r = await api(office, 'POST', 'billing/rentals', { instrument_id: free.id, student_id: students[0].id, term_id: term.id });
    out('made a rental for', r.number, r.student, 'for 2026/27 term 1');
    await page.goto(`${B}/instruments`); await sleep(2500);
    const sel = page.getByLabel('Prodloužit').first();
    const resp = page.waitForResponse((x) => x.url().includes('/renew'));
    await sel.selectOption(term.id);
    const x = await resp;
    out('chose the term the rental already covers -> POST renew status', String(x.status()), await x.text());
    await sleep(1500);
    out('role=alert elements on the page:', String(await page.getByRole('alert').count()), '| role=status:', String(await page.getByRole('status').count()), '| select shows:', await sel.evaluate((s) => s.options[s.selectedIndex].text));
    await page.screenshot({ path: path.join(D, 'WEB-6.png') });
    out('WHY WRONG: the server refused the renewal and the screen says nothing.');
  });

  await run(7, async () => {
    await page.route('**/api/billing/credits', async (route) => { await sleep(2000); await route.continue(); });
    await page.goto(`${B}/invoices`); await sleep(2500);
    const form = page.locator('form').filter({ has: page.locator('input[name="amount"]') });
    const fam = await form.locator('select[name="family_id"]').evaluate((s) => s.options[1].value);
    await form.locator('select[name="family_id"]').selectOption(fam);
    await form.locator('input[name="amount"]').fill('500');
    await form.locator('input[name="reason"]').fill('dvojklik test');
    posts.length = 0;
    out('server answer delayed by 2 s (slow connection); double-click on "Přidat vratku"');
    const statuses = [];
    page.on('response', (r) => { if (r.url().endsWith('/api/billing/credits')) statuses.push(r.status()); });
    await form.getByRole('button', { name: 'Přidat vratku' }).dblclick();
    out('button disabled while the first request runs:', String(await form.getByRole('button').isDisabled()));
    await sleep(5000);
    out('requests sent:', posts.filter((p) => p.includes('credits')));
    out('response statuses:', statuses);
    await page.unroute('**/api/billing/credits');
    fs.writeFileSync(path.join(D, 'stack-web/family7'), fam);
    out('WHY WRONG: one intended credit of 500 CZK was posted twice and both were accepted (201).');
  });

  await run(8, async () => {
    const courses = await api(office, 'GET', 'school/public/courses');
    const course = courses.find((c) => c.name_cs === 'Housle');
    await api(office, 'POST', 'school/public/apply', { parent_name: 'Adam Test', email: 'apply8@example.org', phone: '777888999', first_name: 'Petr', last_name: 'Zkouska', birth_date: '2015-03-03', course_id: course.id, minutes: 45, privacy: true });
    await page.goto(`${B}/applications`); await sleep(2000);
    await page.locator('tr', { hasText: 'Zkouska' }).getByRole('button', { name: 'Otevřít' }).click(); await sleep(3500);
    out('application is for course:', course.name_cs, '(' + course.id + '), 45 min');
    const s = page.locator('select[name="course_id"]');
    out('"Kurz" select in "Nabídnout místo": value =', JSON.stringify(await s.inputValue()), '| shown =', await s.evaluate((e) => e.options[e.selectedIndex].text), '| options =', String(await s.locator('option').count()));
    out('"Délka" input value =', await page.locator('form').filter({ has: s }).locator('input[name="minutes"]').inputValue());
    await s.scrollIntoViewIfNeeded();
    await page.screenshot({ path: path.join(D, 'WEB-8.png'), fullPage: true });
    out('WHY WRONG: the applied-for course is not preselected; the field stays on "choose".');
  });

  await run(2, async () => {
    const terms = await api(office, 'GET', 'billing/terms');
    const term = terms.find((t) => t.year_name === '2026/27' && t.number === 1);
    out('drafts:', JSON.stringify(await api(office, 'POST', 'billing/invoices/drafts', { term_id: term.id })).slice(0, 200));
    out('send:', await api(office, 'POST', 'billing/invoices/send', { term_id: term.id }));
    const inv = (await api(office, 'GET', 'billing/invoices?status=issued')).slice(0, 2);
    const [X, Y] = inv;
    const vs = (i) => i.number.replace('-', '');
    const csv = 'date;amount;currency;variable_symbol;account_name;message\n' +
      `2026-12-01;100;CZK;${vs(X)};Platce A;radek A\n2026-12-02;50;CZK;${vs(Y)};Platce B;radek B\n`;
    out('import:', await api(office, 'POST', 'billing/bank/import', { content: csv }));
    out('invoice X', X.number, 'total', String(X.total), '| invoice Y', Y.number, 'total', String(Y.total));
    await page.goto(`${B}/payments`); await sleep(2500);
    const row = (t) => page.locator('tr', { hasText: t });
    const state = async (t) => ({ invoice: await row(t).getByLabel('Faktura').evaluate((s) => s.options[s.selectedIndex].text), settleTicked: await row(t).locator('input[type=checkbox]').isChecked(), note: await row(t).getByLabel('Poznámka').inputValue() });
    out('row B before:', await state('radek B'));
    await row('radek A').getByLabel('Faktura').selectOption(X.id);
    await row('radek A').locator('input[type=checkbox]').check();
    await row('radek A').getByLabel('Poznámka').fill('poznamka jen pro radek A');
    out('on row A: choose invoice X, tick "accept smaller amount", type a note, press Uzavřít');
    await row('radek A').getByRole('button', { name: 'Uzavřít' }).click(); await sleep(2500);
    out('row A still listed:', String(await row('radek A').count()));
    out('row B after (never touched):', await state('radek B'));
    await page.screenshot({ path: path.join(D, 'WEB-2.png'), fullPage: true });
    posts.length = 0;
    await row('radek B').getByRole('button', { name: 'Přiřadit' }).click(); await sleep(2500);
    out('press Přiřadit on row B without touching anything:', posts);
    const all = await api(office, 'GET', 'billing/invoices?term_id=' + term.id);
    const x = all.find((i) => i.id === X.id);
    out('invoice X', x.number, 'total', String(x.total), 'is now status =', x.status, '(row B paid 50 CZK and carried the symbol of', Y.number + ')');
    out('WHY WRONG: row A\'s invoice, settle tick and note moved to row B; one press settled invoice X as paid with 50 CZK.');
  });
  await browser.close();
})();
