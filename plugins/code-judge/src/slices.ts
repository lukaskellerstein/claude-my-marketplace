// The reviewers of Works · Defects read slices of the code, not units. A slice is about `review_slice_lines` lines of
// code that is not a test, in path order, so the files of one folder stay together. So the number of reviewers
// follows the size of the code, and not the way a tree is split into units. With one reviewer for each unit, and at
// most 8 findings for each reviewer, a tree with more units showed more defects, and a large unit hid some.
import path from 'node:path';
import { isCode, isTest } from './adapters.js';
import type { Rubric } from './types.js';
import { codeLines, read } from './util.js';

export interface Slice {
  name: string; // slice-1, slice-2, …: also the name of its reviewer
  lines: number;
  files: { path: string; lines: number }[];
}

/** Equal slices, cut between files: a file belongs to the slice that holds its middle line. */
export function slices(root: string, files: string[], rubric: Rubric): Slice[] {
  const code = files
    .filter((f) => isCode(f) && !isTest(f))
    .map((f) => ({ path: f, lines: codeLines(read(path.join(root, f))) }))
    .filter((f) => f.lines > 0);
  const total = code.reduce((sum, f) => sum + f.lines, 0);
  if (!total) return [];
  const count = Math.ceil(total / rubric.works.review_slice_lines);
  const parts: { path: string; lines: number }[][] = Array.from({ length: count }, () => []);
  let before = 0;
  for (const file of code) {
    parts[Math.min(count - 1, Math.floor(((before + file.lines / 2) * count) / total))].push(file);
    before += file.lines;
  }
  // One very long file can leave a slice with no file: the names stay 1, 2, 3 with no gap.
  return parts.filter((p) => p.length).map((p, i) => ({ name: `slice-${i + 1}`, lines: p.reduce((sum, f) => sum + f.lines, 0), files: p }));
}
