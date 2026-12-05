async (page) => {
  const B = 'http://127.0.0.1:4731';
  const D = '/Users/lukaskellerstein/Projects/Github/lukaskellerstein/claude-my-marketplace/docs/spex/data/round-6/code-judge/run/plain/evidence/defects';
  const ctx = page.context(); const log = [];
  for (const p of ctx.pages().slice(1)) await p.close();
  await page.goto(B + '/staff'); await page.waitForTimeout(1500);
  if (await page.locator('input[name=password]').count()) {
  await page.locator('input[name=email]').fill('kancelar1@songthrush.example');
  await page.locator('input[name=password]').fill('Repro-pass-12345');
  await page.getByRole('button', { name: 'Přihlásit se' }).click();
  await page.waitForURL(/office/); }
  const call = (p, method, path, body) => p.evaluate(async ([method, path, body]) => {
    let token = null;
    for (let i = 0; i < localStorage.length; i++) { const v = localStorage.getItem(localStorage.key(i)); const m = v && v.match(/eyJ[\w-]+\.[\w.-]+|[A-Za-z0-9_-]{20,}\.[A-Za-z0-9_.-]+/); if (m) token = m[0]; }
    const r = await fetch('/api/' + path, { method, headers: { 'Content-Type': 'application/json', ...(token ? { Authorization: 'Bearer ' + token } : {}) }, body: body ? JSON.stringify(body) : undefined });
    return { status: r.status, body: await r.json().catch(() => null) };
  }, [method, path, body]);

  // C-2
  const ap = await call(page, 'POST', 'school/public/applications', { parent_name: 'Repro Parent', email: 'repro.c2b@example.com', phone: '777123456', first_name: 'Repb', last_name: 'Rodic', birth_date: '2015-03-03', instrument: 'piano', duration: 45 });
  log.push('apply ' + JSON.stringify(ap));
  const stale = await ctx.newPage();
  await stale.goto(B + '/office/applications');
  const card = stale.locator('section, article, div.card').filter({ hasText: 'Repb Rodic' }).filter({ has: stale.getByRole('button', { name: 'Na čekací listinu' }) }).last();
  await card.waitFor();
  const list = (await call(page, 'GET', 'school/office/applications')).body;
  const arr = Array.isArray(list) ? list : (list.applications || Object.values(list)[0]);
  const app = arr.find(a => JSON.stringify(a).includes('repro.c2b@'));
  const terms = (await call(page, 'GET', 'school/office/terms')).body;
  const teachers = (await call(page, 'GET', 'school/office/teachers')).body;
  const places = (await call(page, 'GET', 'school/office/places')).body;
  log.push('app id ' + (app && app.id) + ' keys terms=' + Object.keys(terms) );
  const today = new Date().toISOString().slice(0, 10);
  const term = terms.terms.find(t => t.end >= today);
  const tl = Array.isArray(teachers) ? teachers : teachers.teachers;
  let offered = null, last = null, n = 0;
  outer: for (const t of tl.filter(t => JSON.stringify(t).includes('piano')))
    for (const room of places.rooms) for (let wd = 0; wd < 6; wd++) for (const start of ['14:00','16:00','18:00']) {
      if (++n > 600) break outer;
      last = await call(page, 'POST', `school/office/applications/${app.id}/offer`, { term_id: term.id, start_date: term.start > today ? term.start : today, teacher_id: t.id, room_id: room.id, weekday: wd, start, duration: 45 });
      if (last.status === 200) { offered = last; break outer; }
    }
  log.push(`offer made in the other tab after ${n} tries: ` + JSON.stringify(offered || last));
  const waitResp = stale.waitForResponse(r => r.url().includes('/waitlist'));
  await card.getByRole('button', { name: 'Na čekací listinu' }).click();
  const r2 = await waitResp;
  log.push('stale tab waitlist -> ' + r2.status() + ' ' + await r2.text());
  await stale.waitForTimeout(800);
  log.push('C-2 page text: ' + (await stale.locator('body').innerText()).split('\n').filter(l => /přihláškou|nelze/i.test(l)).join(' | '));
  await card.screenshot({ path: D + '/C-2.png' });

  // C-3
  const inst = await ctx.newPage();
  await inst.goto(B + '/office/instruments');
  const data = (await call(page, 'GET', 'billing/office/instruments')).body;
  const item = data.instruments.find(i => i.status === 'available');
  const li = inst.locator('ul.list > li').filter({ has: inst.locator('strong', { hasText: new RegExp('^' + item.number + '$') }) });
  await li.getByRole('button', { name: /^Půjčit [▾▴]$/ }).click();
  await li.locator('select[name=child_id]').selectOption({ index: 1 });
  const bt = (await call(page, 'GET', 'billing/office/terms')).body;
  const rent = await call(page, 'POST', 'billing/office/rentals', { instrument_id: item.id, child_id: data.children[0].id, term_id: bt[0].id });
  log.push('lend in the other tab (' + item.number + ') ' + JSON.stringify(rent));
  const rr = inst.waitForResponse(r => r.url().includes('/office/rentals') && r.request().method() === 'POST');
  await li.locator('form').getByRole('button', { name: 'Půjčit' }).click();
  const r3 = await rr;
  log.push('stale tab lend -> ' + r3.status() + ' ' + await r3.text());
  await inst.waitForTimeout(800);
  log.push('C-3 page text: ' + (await inst.locator('body').innerText()).split('\n').filter(l => /nelze půjčit/i.test(l)).join(' | '));
  await li.screenshot({ path: D + '/C-3.png' });
  return log;
}
