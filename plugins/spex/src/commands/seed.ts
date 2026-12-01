// `spex seed-decisions <file>`: the decisions a project had before spex, once. A person checks a list first, one
// line for each decision, in the format `spex show --decisions --project` prints. The script writes them to
// specs/decisions-seed.yaml on the base branch, and commits them as `spex commit` commits the notes. From then on a
// seeded decision is accepted like the decision of a closed spec, and a later spec supersedes it the same way.

import { join } from 'node:path';
import { SEED_FILE, parseSeedList, writeSeed } from '../decisions.js';
import { fileExists, readText } from '../io.js';
import { inWorktree, mainRoot } from '../worktree.js';
import type { CmdResult } from './lifecycle.js';
import { commitNotes } from './status.js';

export function seedDecisions(root: string, file: string, message?: string): CmdResult {
  const main = mainRoot(root);
  if (inWorktree(root)) return { ok: false, exit: 6, text: '', findings: [{ severity: 'error', code: 'COMMIT-LEAVE', message: 'the seed is on the base branch, in the main folder, and this session is in a worktree', fix: `Run it in a session on the main folder (${main}).` }] };
  if (fileExists(join(main, SEED_FILE))) return { ok: false, exit: 6, text: '', findings: [{ severity: 'error', code: 'SEED-EXISTS', message: `${SEED_FILE} exists: a project is seeded once`, fix: 'A decision that no longer holds is replaced by a later spec, with supersedes and a why. A missing one is a lasting decision of the next spec that needs it.' }] };
  const src = fileExists(file) ? file : join(root, file);
  if (!fileExists(src)) return { ok: false, exit: 2, text: '', findings: [{ severity: 'error', code: 'SEED-LINE', message: `${file} does not exist`, fix: 'Pass the list a person checked: one line for each decision, `DEC-002-1  <text>  (002)  # <paths>`.' }] };
  const { entries, findings } = parseSeedList(readText(src), file);
  if (findings.length) return { ok: false, exit: 4, text: '', findings };
  // The checks of the commit come first (a git repo, the base branch checked out): a seed written and not committable
  // would refuse the next try with SEED-EXISTS.
  const can = commitNotes(main, '', { preview: true });
  if (!can.ok) return can;
  writeSeed(main, entries);
  const you = entries.filter((e) => e.by === 'you').length;
  const head = `seeded ${entries.length} decision(s) in ${SEED_FILE}: ${you} by you, ${entries.length - you} by an agent. Every later plan reads them (spex show <dir> --decisions --project).`;
  const commit = commitNotes(main, message?.trim() || `specs: ${entries.length} decisions seeded`);
  return { ...commit, text: [head, commit.text].filter(Boolean).join('\n'), data: { ...(commit.data ?? {}), seeded: entries.map((e) => e.id) } };
}
