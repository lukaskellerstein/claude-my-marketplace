async (page) => {
  // The product's real web UI at 4723; every /api call of this one tab is answered by stubs, so no shared data changes.
  const D = '/Users/lukaskellerstein/Projects/Github/lukaskellerstein/claude-my-marketplace/docs/spex/data/round-6/code-judge/run/speckit/evidence/defects';
  const base = 'http://127.0.0.1:4723';
  const ctx = await page.context().browser().newContext({ viewport: { width: 1300, height: 1000 } });
  const p = await ctx.newPage();
  const out = {};
  let role = 'parent', lang = 'en';
  const posts = [];
  const iso = (d) => d.toISOString().slice(0, 10);
  const now = new Date(); const mon = new Date(Date.UTC(now.getFullYear(), now.getMonth(), now.getDate() - ((now.getDay() + 6) % 7), 12));
  const monday = iso(mon);
  const terms = [
    { id: 't1', number: 1, first_day: '2026-09-01', last_day: '2027-01-31', confirm_by: '2027-01-15' },
    { id: 't2', number: 2, first_day: '2027-02-01', last_day: '2027-06-30', confirm_by: null }];
  const enrol = [{ id: 'e1', student: 'Anna Test', course_cs: 'Klavir', course_en: 'Piano', teacher: 'T. Teacher', room: 'R1', weekday: 0, start: '15:00:00', state: 'active', term_id: 't1', group_id: null }];
  const lesson = (id, start) => ({ id, kind: 'group', state: 'cancelled_teacher', day: monday, start, starts_at: monday + 'T' + start, minutes: 45, course_cs: 'Teorie', course_en: 'Theory', teacher_id: 'te1', teacher: 'T. Teacher', room_id: 'r1', room: 'R1', building: 'Main', group_id: 'g1', students: [], started: false, short_notice: false });
  const groups = ['t1', 't2'].map((t, i) => ({ id: 'g' + (i + 1), course_id: 'c1', term_id: t, teacher_id: 'te1', weekday: 0, start: '15:00:00', size_limit: 8, members: 0 }));
  await p.route('**/api/**', async (route) => {
    const req = route.request(); const u = new URL(req.url()); const path = u.pathname.replace(/^\/api\/[a-z]+/, '');
    const json = (b) => route.fulfill({ status: 200, contentType: 'application/json', body: JSON.stringify(b) });
    if (req.method() !== 'GET') {
      const body = req.postDataJSON(); posts.push({ path, body });
      if (path.endsWith('/cancel-days')) {
        const lessons = body.days.filter((d) => new Date(d + 'T12:00:00Z').getUTCDay() === 1).map((day) => ({ day, start: '15:00', students: [{ name: 'Anna Test' }] }));
        return json({ lessons });
      }
      return json({});
    }
    if (path === '/me') return json({ id: 'u', name: 'U', email: 'u@x.example', role, language: lang, family_id: role === 'parent' ? 'f' : null, teacher_id: null });
    if (path === '/enrolments') return json(enrol);
    if (path === '/terms') return json(terms);
    if (path === '/courses') return json([{ id: 'c1', kind: 'group', name_cs: 'Teorie 1' }]);
    if (path === '/teachers') return json([{ id: 'te1', name: 'T. Teacher' }]);
    if (path === '/rooms') return json([{ id: 'r1', name: 'R1' }]);
    if (path === '/families') return json([{ students: [{ id: 's1', name: 'Anna Test' }], contacts: [{ name: 'Mum' }] }]);
    if (path === '/groups') return json(groups);
    if (path === '/lessons') return json([lesson('L-1500', '15:00:00'), lesson('L-1800', '18:00:00')]);
    return json([]);
  });
  const headers = async () => (await p.locator('th').allInnerTexts());
  // WEB-1
  out.w1 = {};
  for (const l of ['en', 'cs']) {
    role = 'parent'; lang = l;
    await p.goto(base + '/confirmation'); await p.getByText('Anna Test').waitFor();
    out.w1['parent_' + l] = await p.locator('th').evaluateAll((e) => e.map((x) => x.textContent));
    await p.screenshot({ path: D + (l === 'en' ? '/WEB-1.png' : '/WEB-1-cs.png') });
  }
  role = 'office'; lang = 'cs';
  await p.goto(base + '/continuation'); await p.locator('select[name=term]').selectOption('t1'); await p.getByText('Anna Test').waitFor();
  out.w1.office = await p.locator('th').evaluateAll((e) => e.map((x) => x.textContent));
  await p.screenshot({ path: D + '/WEB-1-office.png' });
  // WEB-2
  await p.goto(base + '/timetable');
  const moveButtons = p.locator('section').first().locator('tbody button.link');
  await moveButtons.nth(1).waitFor();
  const form = p.locator('section').first().locator('form');
  const state = async () => ({ heading: await p.locator('section').first().locator('h2').nth(1).innerText(), start: await form.locator('input[name=start]').inputValue() });
  await moveButtons.nth(0).click(); out.w2 = { first: await state() };
  await moveButtons.nth(1).click(); out.w2.second = await state();
  await p.screenshot({ path: D + '/WEB-2.png', fullPage: true });
  posts.length = 0;
  await form.locator('input[name=day]').fill('2027-03-02'); await form.locator('button').click(); await p.waitForTimeout(500);
  out.w2.sent = posts.slice();
  // WEB-4
  out.w4 = {
    options: await p.locator('select[name=group_id] option').allInnerTexts(),
    groupsTable: await p.locator('section', { has: p.locator('select[name=group_id]') }).locator('tr').allInnerTexts(),
  };
  await p.locator('section', { has: p.locator('select[name=group_id]') }).screenshot({ path: D + '/WEB-4.png' });
  // WEB-3
  posts.length = 0; const dialogs = [];
  p.on('dialog', async (d) => { dialogs.push(d.message()); await d.accept(); });
  const sec = p.locator('section', { has: p.locator('input[name=first]') });
  await sec.locator('select[name=teacher_id]').selectOption('te1');
  await sec.locator('input[name=first]').fill('2027-02-01');
  await sec.locator('input[name=last]').fill('2027-06-28');
  await sec.locator('button').click(); await p.waitForTimeout(1500);
  out.w3 = { entered: ['2027-02-01', '2027-06-28'], sent: posts.map((x) => ({ path: x.path, confirm: x.body.confirm, count: x.body.days.length, firstDay: x.body.days[0], lastDay: x.body.days.at(-1) })), dialogs, alerts: await p.locator('[role=alert], [role=status]').allInnerTexts() };
  await sec.screenshot({ path: D + '/WEB-3.png' });
  await ctx.close();
  return out;
}
