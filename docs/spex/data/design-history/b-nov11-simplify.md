
===== 2026-11-11T12:26
spex can go from 10 commands to 5 and keep its token saving. The saving comes from the script and the fresh subagents, not from the number of commands. I changed nothing.

---

## 🔴 QUESTIONS

────────────────────────────────────────

### 1 · Do you approve this process of 5 commands?

**Context:** Today one feature takes about 10 commands and 2 to 3 approvals. spec-kit takes 4 (`specify`, `plan`, `tasks`, `implement`). The files stay the same (`spec.md`, `requirements.yaml`, `tasks.yaml`, `tests.yaml`). Only the commands merge.

| New command | Replaces | You do |
|:--|:--|:--|
| `new` | `new` | Answer the rounds, say done |
| `plan` | `requirements`, `clarify`, `research`, `tasks` | Read the digest |
| `build` | `develop-tests`, `develop`, `run-tests`, `fix` | Nothing |
| `review` | `review` | One answer line |
| `ship` | `ship` | Nothing |

- `approve` goes away. The next command is the approval: `build` stamps the records, the tasks and the tests.
- `clarify` and `research` become files that `new` and `plan` read. They are no longer commands.
- `init` and `update` stay as setup commands.
- You run `/clear` between the 5 commands, as now.

**My pick:** yes.

**More:** ⚪ DETAIL → 1

────────────────────────────────────────

### 2 · Do I add a light path for small features now, or later?

**Context:** spex 2.0 dropped `quick`. Every task now gets a test developer, a developer and a reviewer, each a fresh agent. For a feature of 2 tasks this can cost more than spec-kit.

- **A** — later: first the 5 commands, then a measurement on a real feature
- **B** — now: `new` sizes the idea as small, and `build` does it in one chat

**My pick:** A. Without a measurement, the limit for "small" is a guess.

────────────────────────────────────────

Reply `ok` to take all my picks, or answer by number.

---

## 🟡 WARNINGS

- With one `plan` command, you see a wrong record only after the tasks exist. Fix the record and run `plan` again. The rerun adds only what is missing.
- `build` is one long run, and its chat grows with every result. The state is in the files, so `/clear` and a second `build` goes on where it stopped.
- I did not measure tokens. Every cost claim here comes from the skill files, not from a run.

---

## 🟠 PROBLEMS

- **The commands are already one loop.** `fix` reads `develop-tests`, `develop` and `run-tests` and does all three in one run. `requirements` does the steps of `clarify` and `research` itself. So the split into commands gives you extra steps, not extra safety.
- **Three places ask you questions.** The rounds of `new`, step 8 of `requirements`, and `clarify`. After you say "done" in `new`, the decider can answer the rest.
- **`approve` is a turn with no work.** It runs one script command, twice for each feature. `new` already approves the spec when you say "done".
- **No light path.** I estimate about 40 agent starts for a feature of 13 tasks. Each start pays the full Claude Code prompt.
- **`reply.md` is read 10 times for each feature.** That is about 45 KB, close to the 50 KB of the 10 skills together. With 5 commands it is half.
- **`plan` in one chat costs more than two chats.** The part of `tasks` that reads code must move into a subagent, or the merge loses tokens.

---

## ⚪ DETAIL

### For 1 · why the merge is safe

**Where spec-kit loses tokens.** Its `implement` loads `tasks.md`, `plan.md`, `data-model.md`, `contracts/`, `research.md` and the constitution into one chat (`templates/commands/implement.md:90-97`). Then it runs every task in that chat. The chat grows with each task, and every turn pays for all of it.

**Where spex saves them.** Three things, and none is the command count:

1. The script does the gates and prints small slices (`spex show <dir> <task>`).
2. Each task runs in a fresh subagent that reads only its slice.
3. The main chat holds ids and results, never code.

**How the new commands map to spec-kit.**

| spec-kit | spex now | spex proposed |
|:--|:--|:--|
| `specify`, `clarify` | `new` | `new` |
| `plan`, `tasks` | `requirements`, `approve`, `tasks`, `approve` | `plan` |
| `implement` | `develop-tests`, `develop`, `run-tests` | `build` |
| none | `review`, `fix`, `ship` | `review`, `ship` |

**What `build` is.** It is the loop that `fix` has today: ask `spex next`, do the stage it names, ask again. It starts at the `tests` stage, not at the fix tasks. After a review answer, `build` also builds the fix tasks, so `fix` is not needed.

**What stays.** The wall (the writer of a claim never writes its proof), the 8 agents, the script, all four files, and the roadmap logic of `new`.

**What you lose.** The stop between the records and the tasks. You still read both in the `plan` digest before `build`.

> Shape: FINDINGS. Why: I searched and changed nothing.
===== 2026-11-11T12:33
`ship` is the "close this specification" step, and it also merges. My pick: keep it as its own command and rename it to `close`.

What it does today, in order:

1. **Gate.** It checks that every task is done, the tests are green at this tree, and the review is clean.
2. **Re-plan, for a roadmap step only.** It sends what this step learned into the planned steps after it. A decider can split, merge, reorder or drop those steps.
3. **Close the records.** `approved` becomes `built`, and the records this feature replaces become `retired`.
4. **Commit and merge.** It commits if `ship.commit` is true, then runs `ship.cmd` (push, open the request, merge).
5. **Show the agent answers.** It lists every answer given `by: agent` or `by: default`, because no person gave those.

---

## 🔴 QUESTIONS

────────────────────────────────────────

### 1 · Does `ship` stay its own command under the name `close`?

**Context:** Only step 4 is "ship". Steps 2, 3 and 5 are "close the spec", so your reading is right and the name is too narrow. A review can also end with fix picks, and then the order is `review`, `build`, `review`, and only then the close.

| Choice | Gives | Costs |
|:--|:--|:--|
| A — own command, named `close` | The merge has its own typed yes | One more command, a rename |
| B — fold into `review` | 4 commands | A review `ok` merges with no undo |
| C — keep `ship` | No work | The name hides the re-plan |

**My pick:** A. The merge is the one step with no undo, so it gets its own command. Also, the review chat holds the whole diff, and the re-plan on top of it costs the most tokens of any place.

────────────────────────────────────────

Reply `ok` to take my pick, or answer it.

---

## 🟡 WARNINGS

- The rename touches more than the skill. The script command `spex ship`, the config key `ship:` and the `SHIP-*` codes carry the name too. If they change, `update` must migrate old config files.

> Shape: OPTIONS. Why: three good ways, you must pick.
===== 2026-11-11T12:35
Yes, you are right. `review` can close the spec, and `implement` is the better name. The fix path you describe exists already, so no extra command is needed.

How the merged `review` works:

1. **Round 1.** It reads the diff and prints every finding with a fix plan and a pick (`fix`, `defer`, `skip`).
2. **You answer in one line.** `ok` takes every pick.
3. **A `fix` pick exists.** The script turns it into a fix task. NEXT is `implement`, which builds and tests it. Then `review` again, and it checks only the fixes.
4. **No `fix` pick is left.** `review` closes the spec in the same run: re-plan the roadmap, records to `built`, commit, merge.

So the set is `new`, `plan`, `implement`, `review`, plus setup.

---

## 🔴 QUESTIONS

────────────────────────────────────────

### 1 · Is "Next" in your list the `init` command, or a new command?

**Context:** Your list starts with "Next". Today `next` is only a script command, and it prints the NEXT block at the end of each reply. The setup command is `init`. Your text looks dictated, so "Next" can be "init".

- **A** — it is `init`: the set is `init`, `new`, `plan`, `implement`, `review`
- **B** — a new `/spex:next`: one command that runs the stage that waits

**My pick:** A. With 4 work commands, the NEXT block already names the one to type.

────────────────────────────────────────

Reply `ok` to take my pick, or answer it.

---

## 🟡 WARNINGS

- A clean review now merges with no extra word from you. Today, a review with no finding accepts itself, so the merge follows at once. If you want a stop there, leave `ship.cmd` empty: then you merge, and `review --merged` finishes the close.
- The review chat holds the diff, and the re-plan on top of it costs tokens. I will move the re-plan into a subagent, so the main chat stays small.
- A merge can fail (a red check in the forge, a conflict). A second `review` must then skip the review and only retry the close. The script knows the stage, so this is a small rule, but it must be built.

> Shape: ANSWER. Why: you asked, I changed nothing.
===== 2026-11-11T12:39
Yes, that is how it works, with one correction: each step is shaped with `new` first, and only then planned. The divergence case is covered today at three points, and one small gap is left.

**How a big idea runs today**

1. `new <design>` shows one table: number, name, goal, what it depends on, the design sections it covers.
2. You say `ok`. It writes the roadmap file and one stub for each step. A stub holds what the design says, never what the code says.
3. For each step, in order: `new <step folder>` shapes it, then `plan`, `implement`, `review`. A step opens only when every step it depends on is built.

**How a divergence reaches the later steps**

- **When a step closes.** The close collects what the step learned: decisions, concerns, deferred findings, names that came out different. It writes each one into the stubs it changes, as an open question with its source. A decider can then split, merge, reorder, drop or add later steps.
- **When the next step opens.** `new <step folder>` reads the stub, the real decisions and signatures of the built steps, and the code. A name the stub uses that the code does not have becomes a question.
- **When the plan is wrong as a whole.** `new` on the same design again shows the list as keep, change, add and drop. It asks only about the changes.

So the stubs for steps 6 to 15 are cheap on purpose. They are corrected two times before any code is written for them.

---

## 🔴 QUESTIONS

────────────────────────────────────────

### 1 · Does `plan` shape a planned step itself, so that a step needs 3 commands?

**Context:** With 15 steps, `new` then `plan` then `implement` then `review` is 60 commands. The `new` on a stub is short: the design and the earlier steps already answer most of it. But it is the point that checks the stub against the real code.

- **A** — `plan` shapes the stub first, and stops only when a big question is open
- **B** — `new <step folder>` stays its own command, as today

**My pick:** A. It is 45 commands for 15 steps. The cost: `plan` does more in one run, so the shaping must run in a subagent.

────────────────────────────────────────

Reply `ok` to take my pick, or answer it.

---

## 🟠 PROBLEMS

- **Lessons move only at the close.** If step 5 diverges during `implement`, the later stubs learn it when step 5 closes. This is fine when steps run one by one. It is a gap only when two steps that do not depend on each other are open at the same time.
- **The re-plan moves into `review`.** With `ship` gone, the close and its re-plan run at the end of a clean review. This is the part I will put in a subagent.
- **Nothing rewrites a step that has started.** If step 5 changes what step 6 needs while step 6 is already planned, the lesson lands in step 6 as an open question. A person or the decider must then run `plan` on step 6 again.

> Shape: FINDINGS. Why: I read the roadmap rules, changed nothing.
===== 2026-11-11T12:43
Here is the same thing with one example.

**The example.** Your idea is "reports". `new` splits it into 15 specs. Three of them:

- Spec 5: export a report to CSV. The plan says: save the file on disk.
- Spec 7: email a report. Its note says: attach the file from disk.
- Spec 9: clean old files from disk.

**The key point.** After `new`, only spec 1 is a full spec. Specs 2 to 15 are short notes, about one page each. A note becomes a full spec only when its turn comes. So for specs 6 to 15, no detailed plan exists that can go stale.

**The divergence.** You implement spec 5. The disk does not work, so the files go to S3 (a file store in the cloud). Now the notes of spec 7 and spec 9 are wrong.

**What spex does about it, two times:**

1. **When spec 5 is finished.** spex reads what spec 5 really did ("files are in S3"). It opens the notes of specs 6 to 15 and fixes them:
   - Spec 7 gets a line: "Files are in S3 now. Attach from S3? ← from spec 5".
   - Spec 9 has no purpose now. An agent drops it and writes down why.
2. **When spec 7 starts.** spex reads the note, with that line first. It also reads the real code of spec 5. Then it writes the full spec 7 from what exists, not from the old plan.

So the later specs follow the real code, because they are written late.

---

## 🔴 QUESTIONS

────────────────────────────────────────

### 1 · Can `plan` turn a note into a full spec by itself?

**Context:** Today each of the 15 specs needs 4 commands. The first one, `new <spec folder>`, turns the short note into the full spec. I ask if `plan` can do that step too. Then you use `new` one time, for the whole idea, and each spec needs 3 commands: `plan`, `implement`, `review`.

- **A** — yes: `plan` writes the full spec first, and asks you only when a big question is open
- **B** — no: `new <spec folder>` stays, and you answer its questions for every spec

**My pick:** A. It is 45 commands for 15 specs, not 60.

────────────────────────────────────────

Reply `ok` to take my pick, or answer it.

> Shape: ANSWER. Why: you asked, I changed nothing.
===== 2026-11-11T12:51
Yes, there is another option, and it removes both problems. `new` only splits the idea and writes short notes. `plan` does all the thinking for one spec. So you run `new` one time, and nothing is thought through two times.

---

## 🔴 QUESTIONS

────────────────────────────────────────

### 1 · Do you approve this split between `new` and `plan`?

**Context:** Today `new` does two jobs. It splits the idea into specs, and it also writes spec 1 in full. This is why you must run `new` again on spec 2, and why `plan` looks like a copy of it. The fix is one job for each command.

| Command | Input | Output | How often |
|:--|:--|:--|:--|
| `new` | The idea or the design file | A list of specs, one short note each | Once for an idea |
| `plan` | One note | Full spec, requirements, tasks, test plan | Once for a spec |
| `implement` | One planned spec | Code and green tests | Once for a spec |
| `review` | One built spec | Findings, then the close | Once for a spec |

The rules that follow:

1. `new` never writes a full spec, not even for spec 1. Every spec starts as a note.
2. A small idea gives a list of one. `new` says "one spec is enough" and writes one note.
3. `plan` asks you questions only here, and only when the note and the code do not answer them.
4. When a spec closes, `review` corrects the notes of the later specs. This is the divergence case from before.
5. The name stays `new`. `brainstorm` sounds like free talk, and this step ends with files.

**My pick:** yes.

────────────────────────────────────────

Reply `ok` to take my pick, or answer it.

---

## 🟡 WARNINGS

- `plan` becomes the largest command. It can take 2 or 3 replies when questions are open. I will run the requirements and the tasks in subagents, so the chat holds only the questions and the results.
- For a small idea, `new` is a short step with little to decide. It still costs one command. I keep it so that there is one way in, not two.

> Shape: OPTIONS. Why: you asked for another way, I picked.
===== 2026-11-11T12:54
Yes. My word "short note" was wrong. The note is short on new thinking, not on your detail. The rule is: `new` adds nothing and drops nothing, it only sorts what you said by spec.

**What protects your detail today (for a roadmap):**

- **The note carries all of it.** The rule in `skills/new/roadmap.md` says: every name, key, value, file, command and label the design fixes goes into the note, one bullet each. There is no size cap.
- **Each bullet points back.** It carries a link to the section of your file that it came from.
- **The script checks it.** `spex roadmap --coverage` fails when a section of your design has no spec and no reason. `ROADMAP-NAMES` lists every name your design fixes that no note carries.
- **A second reader checks it.** A reviewer agent compares the notes with your design files.
- **Your decisions stay decided.** Later steps may not ask them again or pick another answer. "Brand name: X" in your text is a decision, not a suggestion.

**What is missing, and what I will add in the new design:**

1. **The same checks for one spec.** Today they run only for a roadmap. A small idea gets them too.
2. **Your original text is kept.** If you paste the idea, `new` saves it word for word in the spec folder. If you give a file, the note links to it.
3. **`plan` reads the original, not only the note.** So a detail that the note lost is still there.
4. **`plan` cannot change your decision.** If the code makes your decision not possible, `plan` stops and asks you. It never picks another one by itself.

So the split is: `new` sorts what you said, and `plan` fills in only what you did not say.

> Shape: ANSWER. Why: you asked, I changed nothing.