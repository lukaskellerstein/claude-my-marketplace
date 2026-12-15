import { ApiError } from './api.ts'
import {
  APPLICATION_STATUS,
  INSTRUMENT_STATUS,
  PRICE_CODES,
  fmtDate,
  fmtMonth,
  subjectName,
} from './format.ts'
import type { Lang } from './i18n.ts'

type Params = Record<string, unknown>
type Text = (p: Params, lang: Lang) => [cs: string, en: string]

const s = (value: unknown) => String(value ?? '')
const plain = (cs: string, en: string): Text => () => [cs, en]
const onDate = (cs: string, en: string): Text => (p) => [
  p.date ? `${cs} (${fmtDate(s(p.date), 'cs', true)}).` : `${cs}.`,
  p.date ? `${en} (${fmtDate(s(p.date), 'en', true)}).` : `${en}.`,
]

const NOT_FOUND: Record<string, [string, string]> = {
  account: ['účet', 'account'],
  application: ['přihlášku', 'application'],
  answer: ['tuto odpověď', 'answer'],
  break: ['prázdniny', 'school break'],
  building: ['budovu', 'building'],
  child: ['dítě (údaje se možná teprve přenášejí, zkuste to za chvíli)', 'child'],
  concert: ['koncert', 'concert'],
  continuation: ['dotaz na pokračování', 'request about next term'],
  course: ['kurz', 'course'],
  enrolment: ['zápis', 'enrolment'],
  family: ['rodinu (údaje se možná teprve přenášejí, zkuste to za chvíli)', 'family account'],
  freetime: ['volný termín', 'free time'],
  groupcourse: ['skupinový kurz', 'group course'],
  instrument: ['nástroj', 'instrument'],
  invoice: ['fakturu', 'invoice'],
  lesson: ['lekci', 'lesson'],
  offer: ['nabídku', 'offer'],
  payment: ['platbu', 'payment'],
  refund: ['vratku', 'refund'],
  rental: ['půjčku', 'rental'],
  room: ['učebnu', 'room'],
  slot: ['rozvrhový termín', 'weekly time'],
  teacher: ['učitele (údaje se možná teprve přenášejí, zkuste to za chvíli)', 'teacher'],
  term: ['pololetí (údaje se možná teprve přenášejí, zkuste to za chvíli)', 'term'],
}

/** Every code the backend raises. */
const MESSAGES: Record<string, Text> = {
  // signing in and accounts
  not_signed_in: plain('Nejste přihlášeni. Přihlaste se prosím znovu.', 'You are not signed in. Please sign in again.'),
  forbidden: plain('K tomuto nemáte oprávnění.', 'You are not allowed to do this.'),
  link_invalid: plain(
    'Odkaz už neplatí – byl použit nebo vypršel. Nechte si poslat nový.',
    'This link no longer works – it was used or has expired. Ask for a new one.',
  ),
  too_many_attempts: (p) => [
    `Příliš mnoho pokusů. Zkuste to znovu za ${s(p.minutes)} minut.`,
    `Too many attempts. Try again in ${s(p.minutes)} minutes.`,
  ],
  wrong_login: plain('E-mail nebo heslo nesouhlasí.', 'The email or the password is wrong.'),
  wrong_password: plain('Současné heslo nesouhlasí.', 'The current password is wrong.'),
  password_too_short: (p) => [
    `Heslo musí mít alespoň ${s(p.min)} znaků.`,
    `The password needs at least ${s(p.min)} characters.`,
  ],
  bad_email: plain('Tohle nevypadá jako e-mailová adresa.', 'This does not look like an email address.'),
  email_taken: plain('Tento e-mail už používá někdo jiný.', 'This email address is already in use.'),
  not_found: (p) => {
    const [cs, en] = NOT_FOUND[s(p.what)] ?? ['požadovanou položku', 'item']
    return [`Nepodařilo se najít ${cs}.`, `We could not find the ${en}.`]
  },

  // lessons
  already_replaced: plain(
    'Za tuto lekci už je naplánovaný náhradní termín.',
    'A replacement date is already planned for this lesson.',
  ),
  lesson_cancelled: plain('Tato lekce je zrušená.', 'This lesson is cancelled.'),
  lesson_not_started: plain('Docházku lze zapsat až po začátku lekce.', 'A lesson can be marked only after it starts.'),
  lesson_already_started: plain(
    'Lekce už začala nebo je zapsaná, omluvit ji nelze.',
    'The lesson has already started, it can no longer be excused.',
  ),
  lesson_marked: plain(
    'Lekce už má zapsanou docházku, nelze ji takto zrušit.',
    'The lesson is already marked and cannot be cancelled this way.',
  ),
  mark_missing: (p) => [`Chybí docházka u žáka ${s(p.name)}.`, `The attendance of ${s(p.name)} is missing.`],
  excuse_decides: (p) => [
    `${s(p.name)} má omluvenku od rodičů: zapsat lze jen „přítomen“, nebo to, co plyne z omluvenky.`,
    `${s(p.name)} was excused by a parent, so only "attended" or the result of the excuse can be entered.`,
  ],
  unpaid_invoice: plain(
    'Náhradní hodiny teď nelze objednat: máte fakturu více než 30 dní po splatnosti. Po zaplacení se objednávání zase otevře.',
    'Make-up lessons cannot be booked now: an invoice is more than 30 days overdue. Booking opens again after you pay.',
  ),
  no_makeup_right: plain(
    'Za tuto lekci nelze objednat náhradní hodinu.',
    'There is no make-up lesson to book for this lesson.',
  ),
  time_not_available: plain(
    'Tento termín už není volný. Vyberte prosím jiný.',
    'This time is no longer free. Please choose another one.',
  ),
  outside_terms: plain('Toto datum je mimo pololetí.', 'This date is outside the school term.'),
  needs_24_hours: plain('Termín musí začínat nejdříve za 24 hodin.', 'The time must be at least 24 hours ahead.'),
  only_cancelled_group_lesson: plain(
    'Přesunout lze jen zrušenou skupinovou lekci.',
    'Only a cancelled group lesson can be moved.',
  ),
  in_the_past: plain('Zvolený čas už proběhl.', 'That time is already in the past.'),
  month_closed: (p) => {
    const month = s(p.month)
    return [
      `Měsíc ${fmtMonth(month, 'cs')} je už uzavřený a nedá se v něm nic měnit.`,
      `The month ${fmtMonth(month, 'en')} is closed and cannot be changed.`,
    ]
  },

  // timetable
  needs_drum_room: plain('Bicí lze učit jen v bubenické učebně.', 'Drums are taught only in the drum room.'),
  needs_piano: plain('Klavír lze učit jen v učebně s klavírem.', 'Piano is taught only in a room with a piano.'),
  room_too_small: (p) => [
    `Učebna je pro skupinu malá: vejde se ${s(p.capacity)} lidí, potřeba je ${s(p.needed)}.`,
    `The room is too small: it holds ${s(p.capacity)} people, ${s(p.needed)} are needed.`,
  ],
  building_closed: (p) => [
    `Budova ${s(p.building)} má v tuto dobu zavřeno.`,
    `The building ${s(p.building)} is closed at this time.`,
  ],
  teacher_inactive: plain('Účet tohoto učitele je vypnutý.', 'This teacher is no longer active.'),
  teacher_does_not_teach: (p) => [
    `Učitel tento předmět neučí (${subjectName(s(p.what), 'cs')}).`,
    `The teacher does not teach ${subjectName(s(p.what), 'en')}.`,
  ],
  teacher_not_available: plain(
    'Učitel v tuto dobu v této budově neučí (podle jeho dostupnosti).',
    'The teacher is not available in this building at this time.',
  ),
  room_busy: onDate('Učebna je v tuto dobu obsazená', 'The room is taken at this time'),
  teacher_busy: onDate('Učitel má v tuto dobu něco jiného', 'The teacher is busy at this time'),
  student_busy: onDate('Žák má v tuto dobu jinou lekci', 'The student has another lesson at this time'),
  teacher_travel: onDate(
    'Učitel by nestihl přejít mezi budovami (potřebuje 30 minut)',
    'The teacher needs 30 minutes to get between the buildings',
  ),
  no_lessons_left: plain('V pololetí už žádná taková lekce nezbývá.', 'No lessons are left in this term.'),

  // joining
  application_not_open: (p) => {
    const status = APPLICATION_STATUS[s(p.status)]
    return [
      `S přihláškou ve stavu „${status?.cs ?? 'jiném'}“ to nelze udělat.`,
      `This cannot be done with an application that is ${status?.en ?? 'in another state'}.`,
    ]
  },
  choose_group_lesson: plain('U skupinového kurzu vyberte lekci skupiny.', 'Choose a lesson of the group.'),
  free_day: plain('Na tento den připadá svátek nebo prázdniny.', 'This day is a holiday or in a school break.'),
  wrong_group_lesson: plain('Tato lekce nepatří ke kurzu z přihlášky.', 'This lesson is not of the course applied for.'),
  group_full: plain('Skupina je plná.', 'The group is full.'),
  wrong_age: (p) => [
    `Věk žáka (${s(p.age)}) neodpovídá kurzu pro ${s(p.min)}–${s(p.max)} let.`,
    `The student's age (${s(p.age)}) does not fit this course for ages ${s(p.min)}–${s(p.max)}.`,
  ],
  already_enrolled: plain('Žák už je do tohoto kurzu zapsaný.', 'The student is already enrolled in this course.'),
  choose_group: plain('Vyberte termín skupiny v daném pololetí.', 'Choose the weekly time of the group.'),
  incomplete_place: plain(
    'Vyplňte celé místo: datum nebo den, čas, učitele, učebnu a délku.',
    'Please fill in the whole place: date or day, time, teacher, room and length.',
  ),
  offer_closed: plain('Na tuto nabídku už nelze odpovědět.', 'This offer has already been closed.'),
  no_previous_term: plain('Před tímto pololetím není žádné předchozí.', 'There is no term before this one.'),
  bad_deadline: plain(
    'Termín pro potvrzení musí být od dneška a před začátkem pololetí.',
    'The deadline must be from today and before the term starts.',
  ),
  continuation_closed: plain('Na tento dotaz už bylo odpovězeno.', 'This request has already been answered.'),
  deadline_passed: plain('Termín pro potvrzení už uplynul.', 'The deadline for confirming has passed.'),
  trial_planned: plain(
    'Ve skupině je naplánovaná zkušební hodina; čas lze změnit až po ní.',
    'A trial lesson is planned in this group; change the time after it.',
  ),

  // school year, courses, concerts, public form
  terms_overlap: plain('Pololetí se překrývá s jiným.', 'The term overlaps another one.'),
  term_exists: plain('Toto pololetí už existuje.', 'This term already exists.'),
  term_in_use: plain(
    'V pololetí už je rozvrh, jeho data nelze měnit.',
    'Lessons are planned in this term, its dates cannot change.',
  ),
  bad_course: plain('Zkontrolujte druh, délku a věkové rozmezí kurzu.', 'Check the kind, length and ages of the course.'),
  no_hall: plain('Žádná učebna není označená jako sál.', 'No room is marked as the hall.'),
  duplicate: plain('Takový záznam už existuje (stejný název nebo číslo).', 'This entry already exists.'),
  concert_booked: plain('Rezervovaný koncert nelze smazat.', 'A booked concert cannot be removed.'),
  empty_program: plain('Program koncertu je prázdný.', 'The concert has no program.'),
  bad_birth_date: plain('Zkontrolujte datum narození.', 'Please check the date of birth.'),
  too_many_applications: plain(
    'Z tohoto e-mailu už čeká mnoho přihlášek. Zavolejte prosím do kanceláře.',
    'There are already many applications from this email. Please contact the office.',
  ),

  // money, instruments, pay
  price_missing: (p) => [
    `Pro školní rok ${s(p.school_year)} chybí cena: ${PRICE_CODES[s(p.code)]?.cs ?? 'některá položka'}. Doplní ji ředitel.`,
    `The price for ${PRICE_CODES[s(p.code)]?.en ?? 'an item'} in ${s(p.school_year)} is missing.`,
  ],
  bad_price: plain('Cena musí být celé číslo od 0 do 1 000 000.', 'The price must be a whole number from 0 to 1,000,000.'),
  file_too_big: plain('Soubor je příliš velký (nejvýše 2 MB).', 'The file is too big (2 MB at most).'),
  payment_not_open: plain('Tato platba už je vyřízená.', 'This payment has already been dealt with.'),
  payment_not_czk: plain('Platbu v cizí měně nelze přiřadit k faktuře.', 'A payment in another currency cannot be assigned.'),
  number_taken: plain('Nástroj s tímto číslem už existuje.', 'An instrument with this number already exists.'),
  instrument_not_available: (p) => [
    `Nástroj nelze půjčit, je ${INSTRUMENT_STATUS[s(p.status)] ?? 'nedostupný'}.`,
    'The instrument is not available.',
  ],
  already_returned: plain('Nástroj už je vrácený.', 'The instrument is already returned.'),
  deposit_needs_good_return: plain(
    'Kauci lze vrátit jen po vrácení nástroje v dobrém stavu.',
    'The deposit is paid back only after a return in good condition.',
  ),
  deposit_not_paid: plain(
    'Faktura s kaucí ještě není zaplacená, není co vracet.',
    'The invoice with the deposit is not paid yet.',
  ),
  invoice_not_open: plain('Tuto fakturu už není třeba platit.', 'This invoice does not need to be paid.'),
  no_card_provider: plain('Platba kartou teď není k dispozici.', 'Card payment is not available now.'),
  bank_file_header: plain(
    'Soubor nevypadá jako bankovní výpis. První řádek musí být: date;amount;currency;variable_symbol;account_name;message',
    'This does not look like a bank statement.',
  ),
  bank_file_line: (p) => [
    `Chyba na řádku ${s(p.line)} výpisu. Nenahrálo se nic.`,
    `Line ${s(p.line)} of the statement is wrong. Nothing was loaded.`,
  ],
  bad_month: plain('Neplatný měsíc.', 'Invalid month.'),
  month_not_over: plain('Měsíc ještě neskončil.', 'The month is not over yet.'),
  lessons_unmarked: (p) => [
    `Měsíc nelze uzavřít: nezapsaných lekcí je ${s(p.count)}.`,
    `The month cannot be closed: ${s(p.count)} lessons are not marked.`,
  ],
  rate_missing: (p) => [
    `Chybí hodinová sazba u: ${s(p.teachers)}. Doplní ji ředitel.`,
    `The hourly rate is missing for: ${s(p.teachers)}.`,
  ],
  month_not_closed: plain('Nejprve měsíc uzavřete.', 'Close the month first.'),
  invoice_has_payment: plain(
    'K faktuře je přiřazená platba. Nejprve ji vraťte mezi platby k vyřízení.',
    'A payment is assigned to this invoice.',
  ),

  // messages
  choose_audience: plain('Vyberte, komu psát.', 'Choose who to write to.'),
  no_recipients: plain('Tomuto výběru nelze nikomu poslat zprávu.', 'There is nobody to send this to.'),
}

const FIELDS: Record<string, [string, string]> = {
  parent_name: ['jméno rodiče', "parent's name"],
  email: ['e-mail', 'email'],
  phone: ['telefon', 'phone'],
  first_name: ['jméno', 'first name'],
  last_name: ['příjmení', 'last name'],
  birth_date: ['datum narození', 'date of birth'],
  instrument: ['nástroj', 'instrument'],
  duration: ['délka', 'length'],
  preferred_times: ['vhodné časy', 'preferred times'],
  experience: ['co už umí', 'experience'],
  address: ['adresa', 'address'],
  name: ['jméno / název', 'name'],
  password: ['heslo', 'password'],
  new: ['nové heslo', 'new password'],
  start: ['začátek', 'start'],
  end: ['konec', 'end'],
  date: ['datum', 'date'],
  school_year: ['školní rok (např. 2026/27)', 'school year'],
  capacity: ['kapacita', 'capacity'],
  number: ['číslo', 'number'],
  reason: ['důvod', 'reason'],
  note: ['poznámka', 'note'],
  piece: ['skladba', 'piece'],
}

/** A refusal the screen itself words, already in the right language. */
export class UserError extends Error {}

export function errorText(error: unknown, lang: Lang): string {
  const pick = (cs: string, en: string) => (lang === 'cs' ? cs : en)
  if (error instanceof UserError) return error.message
  if (!(error instanceof ApiError)) {
    return pick('Něco se nepovedlo. Zkuste to prosím znovu.', 'Something went wrong. Please try again.')
  }
  if (error.code && MESSAGES[error.code]) {
    const [cs, en] = MESSAGES[error.code]!(error.params, lang)
    return pick(cs, en)
  }
  if (error.status === 422) {
    const names = [...new Set(error.fields.map((f) => FIELDS[f]?.[lang === 'cs' ? 0 : 1]).filter(Boolean))]
    return names.length
      ? pick(`Zkontrolujte prosím: ${names.join(', ')}.`, `Please check: ${names.join(', ')}.`)
      : pick('Zkontrolujte prosím vyplněné údaje.', 'Please check what you filled in.')
  }
  if (error.status === 0) {
    return pick('Nelze se spojit se serverem. Zkontrolujte připojení.', 'Cannot reach the server. Check your connection.')
  }
  if (error.status === 429) {
    return pick('Příliš mnoho požadavků. Chvíli počkejte.', 'Too many requests. Please wait a moment.')
  }
  if (error.status === 413) return pick('Soubor je příliš velký.', 'The file is too big.')
  if (error.status >= 502) {
    return pick('Systém je chvíli nedostupný. Zkuste to za minutu.', 'The system is unavailable. Try again in a minute.')
  }
  return pick(
    'Něco se nepovedlo. Zkontrolujte, zda stejný název už neexistuje, a zkuste to znovu.',
    'Something went wrong. Please try again.',
  )
}
