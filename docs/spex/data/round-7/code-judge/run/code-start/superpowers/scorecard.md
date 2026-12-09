# code-judge · r7-superpowers-start

**Not complete: Works, Tests did not run in full. The total is not final.**

**Total 73.4 / 100** · task mode · task songthrush-r7 · commit 8ee05b6bfffb · 2026-12-09

| Angle | Score | Weight | Counts | Lines |
|:--|--:|--:|:--|:--|
| Works | n/a | 35 | yes | asked n/a/60 · defects n/a/25 · runs n/a/15 |
| Code | 73.4 | 25 | yes | clean 15/20 · solid 15/20 · easy_to_read 11.4/20 · simple 15/20 · technologies 17/20 |
| Tests | n/a | 15 | yes | breaks n/a/100 |
| Docs | n/a | 15 | no | start n/a/25 · truth n/a/25 · architecture n/a/25 · history n/a/25 |
| Ship | n/a | 10 | no | present n/a/20 · builds n/a/20 · valid n/a/20 · safe n/a/20 · ci n/a/20 |

## Works
- asked: the checklist did not run
- defects: no reviewer ran
- runs: `code-judge runs` did not run

## Code
- unit backend — api, python, 1885 lines, share 33%
  - clean: runs 4 4 4 → level 4
    - st_billing/api.py:1 import datetime as dt is never used
  - solid: runs 4 4 4 → level 4
    - st_billing/invoicing.py:57 pending_lines does courses, sibling discount and rentals in one function
  - easy_to_read: runs 4 4 4 → level 3 — cap: st_billing/invoicing.py:57 has complexity 24
    - st_billing/invoicing.py:93 rental held test and chain walk need a second read
  - simple: runs 4 4 5 → level 4
    - st_common/events.py:121 nested reconnect loop with task cleanup is heavy for the need
  - technologies: runs 4 4 4 → level 4
    - st_common/app.py:71 openapi_url=None turns off the FastAPI contract, so none matches the code
- unit backend/st_school — library, python, 2077 lines, share 36%
  - clean: runs 4 4 4 → level 4
    - lessons.py:278 term, day-off and past checks copied from joining.trial
  - solid: runs 4 4 3 → level 4
    - joining.py:1 one module holds applying, trials, offers, waiting list, slots and re-enrolment
  - easy_to_read: runs 3 4 3 → level 3
    - sample.py:26 122-line function with nesting of 6 levels
  - simple: runs 4 4 4 → level 4
    - joining.py:18 apply has many parameters and a by_family flag that mixes two callers
  - technologies: runs 5 5 5 → level 5
- unit ops — unknown, generic, 243 lines, share 4%
  - clean: runs 4 4 4 → level 4
    - e2e.py:95 needless generator expression over setup teachers
  - solid: runs 3 4 4 → level 4
    - e2e.py:66 one flat script holds every scenario with no functions per feature
  - easy_to_read: runs 3 3 3 → level 3
    - e2e.py:117 lambda builds a tuple for its side effect and then an and-chain
  - simple: runs 4 4 4 → level 4
    - e2e.py:94 nested loops could be a single product search
  - technologies: runs 5 5 5 → level 5
- unit web — ui, node, 1580 lines, share 27%
  - clean: runs 4 3 4 → level 4
    - src/pages/office/other.tsx:30 alert() used for feedback while the rest of the app uses the say toast
  - solid: runs 4 3 4 → level 4
    - src/ui.tsx:16 ui.tsx holds context, hooks, form, table and layout pieces in one file
  - easy_to_read: runs 4 3 4 → level 4
    - src/ui.tsx:81 the null/number conversion rules in Form submit need a second read
  - simple: runs 4 4 4 → level 4
    - src/ui.tsx:67 Form has a generic field-spec layer with reset, onChange and inline options that add indirection
  - technologies: runs 4 4 4 → level 4
    - src/ui.tsx:93 any used for event and values, weakening the TypeScript use

## Tests
- breaks: `code-judge breaks` did not run
- coverage, no points: n/a
- kept up to date, no points: n/a (too few commits)

## Docs
- start: the commands of the docs did not run
- truth: the docs judge gave no level with evidence
- architecture: the docs judge gave no level with evidence
- history: the docs judge gave no level with evidence

## Ship
- present: `code-judge ship` did not run
- builds: `code-judge ship` did not run
- valid: `code-judge ship` did not run
- safe: `code-judge ship` did not run
- ci: `code-judge ship` did not run

## Skipped and notes
- unit ops: the signs for its kind disagree, so the kind is unknown
- task mode: Docs and Ship show, and they do not count
- the size cap of Simple is applied by `code-judge compare`, which sees the other results

## Versions
- plugin 0.2.0 · rubric 2 · model claude-sonnet-5-5
- tools: lizard 1.26.1, typescript 7.0.2, @types/node 26.6.11, @biomejs/biome 2.6.9, jscpd 5.4.3, c8 12.0.0
- test files: tests/ test/ __tests__/ e2e/ *.test.* *.spec.* test_*.py *_test.py conftest.py *_test.go
