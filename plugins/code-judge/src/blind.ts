// A line that names a tool, or carries one of its ids, tells a reader who built the code.
import fs from 'node:fs';
import path from 'node:path';
import type { Rubric } from './types.js';
import { isText, read } from './util.js';

const LOCKFILE = /(^|\/)(package-lock\.json|pnpm-lock\.yaml|yarn\.lock|uv\.lock|poetry\.lock|go\.sum)$/;

/**
 * Hide every tool name (`TOOL`) and every id (`ID`) in the files of a copy. A line stays a line, so a line number is
 * the same in the copy and in the tree. Returns the places that were changed, as `file:line`.
 */
export function hideNames(dir: string, files: string[], rubric: Rubric): string[] {
  const ids = new RegExp(rubric.blind.ids.join('|'), 'g');
  const tools = new RegExp(`\\b(${rubric.blind.tools.join('|')})\\b`, 'gi');
  const places: string[] = [];
  for (const rel of files) {
    const file = path.join(dir, rel);
    if (LOCKFILE.test(rel) || !isText(file)) continue;
    const text = read(file);
    let changed = false;
    const hidden = text.split('\n').map((line, i) => {
      const clean = line.replace(ids, 'ID').replace(tools, 'TOOL');
      if (clean !== line) {
        places.push(`${rel}:${i + 1}`);
        changed = true;
      }
      return clean;
    });
    if (changed) fs.writeFileSync(file, hidden.join('\n'));
  }
  return places;
}
