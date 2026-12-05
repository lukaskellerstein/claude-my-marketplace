# Events (NATS)

Subject `songthrush.<service>.<name>.v1`. Envelope: `id`, `name`, `occurred_at`, `data`.
Delivery is at least once; a consumer ignores an `id` it has processed. Events carry the current
state of what changed, so applying a newer one over an older one is safe; each has a `version` per
object and older versions are ignored. New fields may be added; changing meaning needs a new `v`.

Streams keep messages at most 30 days; `signin_link_requested` has its own stream kept at most
1 hour (research R18).

| From | Event | Used by |
|:--|:--|:--|
| identity | `signin_link_requested` (address, language, link, expiry) | messages |
| identity | `application_email_confirmed` (application id) | school |
| school | `application_submitted` (id, email, language) | identity |
| school | `family_changed` (contacts, students, language, left_on) | identity, billing, messages |
| school | `family_erased` (family id) | identity, billing, messages |
| school | `teacher_changed` | identity, billing |
| school | `course_changed` (id, kind, minutes, name_cs, name_en) | billing |
| school | `term_changed` (school year, term, first_day, last_day, confirm_by) | billing |
| school | `enrolment_changed` (enrolment id, student, family, course, term, state, N, k, starts_on, ends_on, any_lesson_taken) | billing |
| school | `place_offered` (family, application, course, weekday, start, teacher name) | messages |
| school | `lessons_cancelled` (lessons, families, by, same_day) | messages |
| school | `makeup_booked` | messages |
| school | `makeup_expired` (term, enrolment, lesson ids) | billing |
| billing | `invoice_issued` (number, family, enrolment ids) | messages, school |
| billing | `payment_reminder_due` | messages |
| billing | `family_block_changed` (family, blocked) | school |

The backup container sends no event: it writes `status/status.json` (ok, at, last_ok, error)
beside the copies, and messages reads it for `/system-status`.

## Request and reply

| Subject | Asked by | Answer |
|:--|:--|:--|
| `songthrush.school.freeze_month` | billing | unmarked lessons, or: month locked plus every countable lesson (teacher, kind, minutes, date). Asking again returns the same. |
| `songthrush.<service>.export_family` | school | that service's data about the family |
| `songthrush.school.audience` | messages | family ids for one teacher, one course or the school |
| `songthrush.billing.family_balance` | school | money owed by and to the family |

If a reply does not come, the user is told to try again; nothing is half done.
