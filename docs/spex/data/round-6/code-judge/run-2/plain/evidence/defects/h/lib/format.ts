import type { Lang } from './i18n.ts'
import type { Course } from './types'

const locale = (lang: Lang) => (lang === 'cs' ? 'cs-CZ' : 'en-GB')

/* ---- dates: the server sends Brno local dates as YYYY-MM-DD and times as HH:MM ---- */

export const parseDay = (value: string) => new Date(`${value.slice(0, 10)}T00:00:00Z`)
export const isoDay = (date: Date) => date.toISOString().slice(0, 10)

export function fmtDate(value: string, lang: Lang, weekday = false): string {
  return new Intl.DateTimeFormat(locale(lang), {
    day: 'numeric',
    month: lang === 'cs' ? 'numeric' : 'long',
    year: 'numeric',
    weekday: weekday ? 'long' : undefined,
    timeZone: 'UTC',
  }).format(parseDay(value))
}

/** A moment (with time zone) as Brno date and time. */
export function fmtMoment(value: string, lang: Lang): string {
  return new Intl.DateTimeFormat(locale(lang), {
    dateStyle: 'medium',
    timeStyle: 'short',
    timeZone: 'Europe/Prague',
  }).format(new Date(value))
}

export function fmtMonth(value: string, lang: Lang): string {
  return new Intl.DateTimeFormat(locale(lang), { month: 'long', year: 'numeric', timeZone: 'UTC' }).format(
    parseDay(`${value}-01`),
  )
}

export function today(): string {
  return new Intl.DateTimeFormat('en-CA', { timeZone: 'Europe/Prague' }).format(new Date())
}

export function addDays(value: string, days: number): string {
  const date = parseDay(value)
  date.setUTCDate(date.getUTCDate() + days)
  return isoDay(date)
}

/** 0 = Monday, as in the backend. */
export const weekdayOf = (value: string) => (parseDay(value).getUTCDay() + 6) % 7
export const mondayOf = (value: string) => addDays(value, -weekdayOf(value))

export const WEEKDAYS: Record<Lang, string[]> = {
  cs: ['pondělí', 'úterý', 'středa', 'čtvrtek', 'pátek', 'sobota', 'neděle'],
  en: ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday'],
}

/** The moment of a Brno local date and time, whatever the time zone of this computer. */
export function pragueInstant(day: string, time: string): number {
  const wanted = Date.parse(`${day}T${time}:00Z`)
  const parts = new Intl.DateTimeFormat('en-CA', {
    timeZone: 'Europe/Prague',
    year: 'numeric',
    month: '2-digit',
    day: '2-digit',
    hour: '2-digit',
    minute: '2-digit',
    hourCycle: 'h23',
  })
  const offsetAt = (instant: number) => {
    const p = Object.fromEntries(parts.formatToParts(new Date(instant)).map((x) => [x.type, x.value]))
    return Date.parse(`${p.year}-${p.month}-${p.day}T${p.hour}:${p.minute}:00Z`) - instant
  }
  const guess = wanted - offsetAt(wanted)
  return wanted - offsetAt(guess)
}

export const hasStarted = (day: string, time: string) => pragueInstant(day, time) <= Date.now()
export const atLeastDayAhead = (day: string, time: string) =>
  pragueInstant(day, time) - Date.now() >= 24 * 3600 * 1000

export function endTime(start: string, duration: number): string {
  const [h = 0, m = 0] = start.split(':').map(Number)
  const total = h * 60 + m + duration
  return `${String(Math.floor(total / 60)).padStart(2, '0')}:${String(total % 60).padStart(2, '0')}`
}

/* ---- money and numbers ---- */

export function money(amount: number, lang: Lang): string {
  const number = new Intl.NumberFormat(locale(lang), { maximumFractionDigits: 2 }).format(amount)
  return lang === 'cs' ? `${number} Kč` : `${number} CZK`
}

/* ---- names ---- */

export const INSTRUMENTS: Record<string, Record<Lang, string>> = {
  piano: { cs: 'klavír', en: 'piano' },
  violin: { cs: 'housle', en: 'violin' },
  cello: { cs: 'violoncello', en: 'cello' },
  guitar: { cs: 'kytara', en: 'guitar' },
  flute: { cs: 'flétna', en: 'flute' },
  drums: { cs: 'bicí', en: 'drums' },
  singing: { cs: 'zpěv', en: 'singing' },
}

export const GROUP_KINDS: Record<string, Record<Lang, string>> = {
  theory: { cs: 'hudební teorie', en: 'music theory' },
  songbirds: { cs: 'Skřivánci', en: 'Little Songbirds' },
  ensemble: { cs: 'soubor', en: 'ensemble' },
}

/** An instrument or a kind of group course. */
export const subjectName = (code: string, lang: Lang) =>
  (INSTRUMENTS[code] ?? GROUP_KINDS[code])?.[lang] ?? (lang === 'cs' ? 'tento předmět' : 'this subject')

export function courseName(course: Course, lang: Lang, withDuration = false): string {
  const name = course.group ? course.group[lang] : course.instrument ? subjectName(course.instrument, lang) : '—'
  return withDuration && course.duration ? `${name} (${course.duration} min)` : name
}

export const PRICE_CODES: Record<string, Record<Lang, string>> = {
  'individual-30': { cs: 'Individuální lekce, 30 minut', en: 'Individual lesson, 30 minutes' },
  'individual-45': { cs: 'Individuální lekce, 45 minut', en: 'Individual lesson, 45 minutes' },
  'individual-60': { cs: 'Individuální lekce, 60 minut', en: 'Individual lesson, 60 minutes' },
  theory: { cs: 'Hudební teorie', en: 'Music theory' },
  songbirds: { cs: 'Skřivánci', en: 'Little Songbirds' },
  ensemble: { cs: 'Soubor', en: 'Ensemble' },
  'instrument-rent': { cs: 'Půjčovné za nástroj', en: 'Instrument rent' },
  'instrument-deposit': { cs: 'Vratná kauce za nástroj (platí se jednou)', en: 'Refundable instrument deposit (paid once)' },
}

export const APPLICATION_STATUS: Record<string, Record<Lang, string>> = {
  new: { cs: 'nová', en: 'received' },
  trial: { cs: 'pozvána na zkušební hodinu', en: 'invited to a trial lesson' },
  waiting: { cs: 'na čekací listině', en: 'on the waiting list' },
  offered: { cs: 'nabídnuto místo', en: 'a place is offered' },
  accepted: { cs: 'přijata', en: 'accepted' },
  declined: { cs: 'odmítnutá', en: 'declined' },
  closed: { cs: 'uzavřená', en: 'closed' },
}

export const INSTRUMENT_STATUS: Record<string, string> = {
  available: 'volný',
  rented: 'půjčený',
  repair: 'v opravě',
  retired: 'vyřazený',
}

export function termName(school_year: string, number: number, lang: Lang): string {
  return lang === 'cs' ? `${school_year}, ${number}. pololetí` : `${school_year}, term ${number}`
}

/** The label billing keeps on invoices: "2026/27 / 1". */
export function termLabel(label: string, lang: Lang): string {
  const match = /^(.+) \/ (\d)$/.exec(label)
  return match ? termName(match[1]!, Number(match[2]), lang) : label
}
