import { createRequire } from 'node:module'
import { existsSync, readdirSync, readFileSync, writeFileSync } from 'node:fs'
const { chromium } = createRequire(import.meta.url)('/Users/lukaskellerstein/.npm/_npx/9833c18b2d85bc59/node_modules/playwright-core')
const E = new URL('..', import.meta.url).pathname
const W = new URL('.', import.meta.url).pathname
const U = 'http://127.0.0.1:4799'
const sleep = (ms) => new Promise((r) => setTimeout(r, ms))
const log = {}
let out = []
const say = (...a) => { const s = a.join(' '); out.push(s); console.log(s) }
const save = (id, why) => { writeFileSync(`${E}${id}.txt`, `Command: node evidence/defects/_w/run.mjs (own copy of the product on ${U}, project cj6repro)\n\n${out.join('\n')}\n\nWhy this is wrong: ${why}\n`); out = [] }

const browser = await chromium.launch()
const office = await browser.newContext({ viewport: { width: 1300, height: 1000 } })
const call = async (method, path, data) => {
  const r = await office.request.fetch(U + path, { method, data })
  const t = await r.text()
  if (!r.ok()) throw new Error(`${method} ${path} ${r.status()} ${t}`)
  return t ? JSON.parse(t) : null
}
await call('POST', '/api/identity/login', { email: 'dir@example.com', password: 'correct-horse-battery' })
const stamp = Date.now() % 100000
const email = `eng${stamp}@example.com`
const family = await call('POST', '/api/school/families', { email, name: 'Emma English', phone: '+420600000000', language: 'en', students: [{ name: 'Eve English', birth_date: '2015-05-05' }] })

// WEB-1
for (let i = 0; i < 20; i++) {
  await call('POST', '/api/identity/parent-link', { email, language: 'en' })
  await sleep(1500)
  var mail = (existsSync(W + 'outbox/email') ? readdirSync(W + 'outbox/email') : []).map((f) => readFileSync(W + 'outbox/email/' + f, 'utf8')).filter((t) => t.includes(email) && t.includes('token='))
  if (mail.length) break
}
const link = mail.at(-1).replace(/=\r?\n/g, '').match(/https?:\/\/[^\s"<]*\/signin[^\s"<]*/)[0]
const path = link.replace(/^https?:\/\/[^/]+/, '')
say('WEB-1: link in the outbox email:', link.replace(/token=.*/, 'token=...'))
const parent = await browser.newContext({ viewport: { width: 1100, height: 700 }, locale: 'en-GB' })
const p = await parent.newPage()
await p.goto(U + path)
const state = async (when) => say(`${when}: url=${p.url().replace(U, '').replace(/token=.*/, 'token=...')} html lang=${await p.evaluate(() => document.documentElement.lang)} stored=${await p.evaluate(() => localStorage.getItem('songthrush.language'))} nav="${(await p.locator('nav, h2').first().innerText()).replace(/\n/g, ' | ')}"`)
await p.waitForSelector('h2'); await state('link opened')
await p.getByRole('button', { name: 'Sign in' }).click()
await p.waitForSelector('nav'); await sleep(800); await state('after sign-in')
await p.screenshot({ path: E + 'WEB-1-before-reload.png' })
await p.reload(); await p.waitForSelector('nav'); await sleep(800); await state('after reload')
await p.screenshot({ path: E + 'WEB-1.png' })
save('WEB-1', 'the parent asked for and signed in with the English link, yet after one reload the same screens are Czech because ?lang was never stored.')

// WEB-2
const kinds = (await call('GET', '/api/school/courses')).instruments
const inst = await call('POST', '/api/school/rental-instruments', { number: `R-${stamp}`, instrument_id: kinds[0].id, size: '', condition: 'good' })
const student = family.students[0].id
const rental = await call('POST', '/api/school/rentals', { rental_instrument_id: inst.id, student_id: student, year: 2026, term: 1 })
say('WEB-2: rented', inst.number, 'rental', rental.id, 'to Eve English, term 1 2026')
say('send term invoices:', JSON.stringify(await call('POST', '/api/school/term-invoices', { year: 2026, term: 1 })))
// the deposit is listed once the instrument is returned
await call('POST', `/api/school/rentals/${rental.id}/return`, { condition: 'good' })
let dep
for (let i = 0; i < 40; i++) {
  dep = (await call('GET', '/api/billing/deposits')).find((d) => d.rental_id === rental.id)
  if (dep?.invoice) break
  await sleep(1000)
}
say('deposit before loading the bank file:', JSON.stringify(dep))
const inv = (await call('GET', '/api/billing/invoices')).find((i) => i.number === dep.invoice)
const csv = `date;amount;currency;variable_symbol;account_name;message\n2026-12-04;${inv.total};CZK;${inv.number.replace('-', '')};English;rent\n`
writeFileSync(W + 'bank.csv', csv)
say('bank.csv:\n' + csv)
const o = await office.newPage()
await o.goto(U + '/payments')
const line = o.locator('p', { hasText: 'Eve English' }).filter({ hasText: inst.number })
await line.waitFor()
say('deposit line before load:', await line.innerText())
let depGets = 0
o.on('request', (r) => r.url().endsWith('/api/billing/deposits') && depGets++)
await o.locator('input[type=file]').setInputFiles(W + 'bank.csv')
await sleep(5000)
say('screen after load:', (await o.locator('main p').allInnerTexts()).find((t) => t.includes(':') && t.includes('·') && !t.includes('Eve')))
say('deposit line 5 s after load:', await line.innerText())
say('GET /api/billing/deposits requests made by the page after the load:', String(depGets))
say('server state of the same deposit:', JSON.stringify((await call('GET', '/api/billing/deposits')).find((d) => d.rental_id === rental.id)))
say('invoice state on the server:', (await call('GET', '/api/billing/invoices')).find((i) => i.id === inv.id).state)
await line.scrollIntoViewIfNeeded()
await o.screenshot({ path: E + 'WEB-2.png', fullPage: true })
await o.reload(); await line.waitFor()
say('deposit line after a page reload:', await line.innerText())
save('WEB-2', 'the invoice is paid on the server, but the open Payments screen still says it is not paid until a reload.')

// WEB-3
const inst2 = await call('POST', '/api/school/rental-instruments', { number: `S-${stamp}`, instrument_id: kinds[0].id, size: '', condition: 'good' })
await o.goto(U + '/rentals')
await o.getByText(inst2.number, { exact: true }).waitFor()
const alerts = async () => JSON.stringify(await o.locator('[role=alert]').allInnerTexts())
await o.getByRole('button', { name: 'Nový nástroj' }).click()
const form = o.locator('form').first()
await form.locator('input').first().fill(inst.number)
await form.locator('select').first().selectOption(String(kinds[0].id))
await form.locator('button[type=submit]').click()
await sleep(1500)
say('WEB-3: saved a new instrument with the used number', inst.number, '-> alerts:', await alerts())
const rentForm = o.locator('form').filter({ has: o.getByRole('button', { name: 'Půjčit' }) })
await rentForm.locator('select').nth(0).selectOption(String(inst2.id))
await rentForm.locator('select').nth(1).selectOption(String(student))
// another office person rents the same instrument meanwhile
await call('POST', '/api/school/rentals', { rental_instrument_id: inst2.id, student_id: student, year: 2026, term: 1 })
const resp = o.waitForResponse((r) => r.url().endsWith('/api/school/rentals') && r.request().method() === 'POST')
await rentForm.getByRole('button', { name: 'Půjčit' }).click()
const r = await resp
say('rent submitted in the page -> server answered', String(r.status()), await r.text())
await sleep(1500)
say('alerts after the refused rent:', await alerts())
await o.screenshot({ path: E + 'WEB-3.png', fullPage: true })
save('WEB-3', 'the rent was refused as already_rented, but the only message on the page is the old "number taken" error of the instrument form.')
await browser.close()
