// `code-judge compare`: scorecards of the same task side by side, and a verdict by the owner's rule. A tool may cost
// a little more only when its outcome is far better. With the same outcome it must be cheaper and faster.
import path from 'node:path';
import { ANGLES, loadRubric } from './types.js';
import { type Scorecard, codeAngle, totalOf } from './total.js';
import { die, exists, median, readJson, round1, write } from './util.js';

interface Group {
  tool: string;
  runs: number;
  total: number;
  usd?: number;
  minutes?: number;
}

function verdict(a: Group, b: Group, limits: { same: number; far: number; little: number }): string {
  const gap = round1(a.total - b.total);
  const costs = [a.usd, b.usd, a.minutes, b.minutes].every((v) => v !== undefined);
  if (!costs) return gap <= limits.same ? `${a.tool} and ${b.tool}: the same outcome (gap ${gap}). No cost is given, so no winner.` : `${a.tool} has the better outcome by ${gap} points. No cost is given, so that is all.`;
  const cheaper = (x: Group, y: Group) => x.usd! <= y.usd! && x.minutes! <= y.minutes! && (x.usd! < y.usd! || x.minutes! < y.minutes!);
  const times = `${round1(a.usd! / b.usd!)} times the cost and ${round1(a.minutes! / b.minutes!)} times the minutes`;
  if (gap <= limits.same) {
    if (cheaper(a, b)) return `${a.tool} wins: the same outcome (gap ${gap}), and it is cheaper and faster.`;
    if (cheaper(b, a)) return `${b.tool} wins: the same outcome (gap ${gap}), and it is cheaper and faster.`;
    return `No winner: the same outcome (gap ${gap}), and neither is both cheaper and faster.`;
  }
  if (gap >= limits.far) {
    if (a.usd! <= limits.little * b.usd! && a.minutes! <= limits.little * b.minutes!) return `${a.tool} wins: far better (gap ${gap}), at ${times}.`;
    return `${a.tool} is far better (gap ${gap}), at ${times}: the owner decides.`;
  }
  if (a.usd! <= b.usd! && a.minutes! <= b.minutes!) return `${a.tool} wins: better by ${gap} points, and not more costly or slower.`;
  return `${b.tool} wins: ${a.tool} is better by ${gap} points, which is not far better, at ${times}.`;
}

export function compare(inputs: string[], force: boolean, outFile?: string): string {
  if (inputs.length < 2) die('compare needs two scorecards or more');
  const rubric = loadRubric();
  const cards: Scorecard[] = inputs.map((input) => {
    const file = input.endsWith('.json') ? input : path.join(input, 'scorecard.json');
    return exists(file) ? readJson(file) : die(`no scorecard at ${file}`);
  });
  const differs = (pick: (c: Scorecard) => unknown) => new Set(cards.map((c) => String(pick(c)))).size > 1;
  const problems = [
    differs((c) => c.versions.rubric) && 'the rubric versions differ',
    differs((c) => c.versions.model) && 'the judging models differ',
    differs((c) => c.mode) && 'the modes differ',
    differs((c) => c.task) && 'the tasks differ',
    cards.some((c) => c.invalid) && `a scorecard is invalid (${cards.find((c) => c.invalid)!.label})`,
  ].filter(Boolean);
  if (problems.length && !force) die(`these scorecards do not compare: ${problems.join(', ')}. Use --force to compare them anyway.`);

  // The size cap of Simple: code lines against the smallest result that passes Asked as well.
  const asked = (c: Scorecard) => c.angles.works.lines.asked?.points ?? 0;
  const sizes: string[] = [];
  if (cards.every((c) => c.mode === 'task')) {
    for (const card of cards) {
      const smallest = Math.min(...cards.filter((o) => asked(o) >= asked(card)).map((o) => o.code.codeLines));
      const factor = smallest ? card.code.codeLines / smallest : 1;
      const step = [...(rubric.code.caps.size_factor as any[])].sort((x, y) => y.over - x.over).find((s) => factor > s.over);
      if (!step) continue;
      const before = card.angles.code.score;
      const result = codeAngle(card.code, rubric, { criterion: step.criterion, level: step.level, why: `the code is ${round1(factor)} times the smallest result that passes as well` });
      card.angles.code = { ...card.angles.code, ...result };
      card.total = totalOf(card.angles, card.weights);
      sizes.push(`${card.label}: ${card.code.codeLines} code lines is ${round1(factor)} times the smallest (${smallest}). Simple is capped at ${step.level}: Code ${before} → ${result.score}.`);
    }
  }

  const show = (n: number | null | undefined) => (n === null || n === undefined ? 'n/a' : String(n));
  const out: string[] = ['# code-judge · compare', '', `Task ${cards[0].task ?? '(project mode)'} · rubric ${cards[0].versions.rubric} · model ${cards[0].versions.model}`, ''];
  if (problems.length) out.push(`**Forced: ${problems.join(', ')}.**`, '');
  out.push('| Result | Total | Works | Code | Tests | Docs | Ship | USD | Minutes |', '|:--|--:|--:|--:|--:|--:|--:|--:|--:|');
  for (const c of cards) {
    const cells = ANGLES.map((a) => `${show(c.angles[a].score)}${c.angles[a].counts ? '' : '*'}`);
    out.push(`| ${c.label}${c.partial.length ? ' ⚠' : ''} | **${show(c.total)}** | ${cells.join(' | ')} | ${show(c.cost?.usd)} | ${show(c.cost?.minutes)} |`);
  }
  out.push('', '`*` shown, and it does not count in the total.');
  for (const c of cards.filter((x) => x.partial.length)) out.push(`⚠ ${c.label}: ${c.partial.join(', ')} did not run in full.`);
  for (const c of cards.filter((x) => x.notes.some((n) => n.includes('inside the sandbox')))) out.push(`⚠ ${c.label}: the script ran inside the sandbox, so tests that need a browser can be skipped.`);
  if (sizes.length) out.push('', '## Size', ...sizes.map((s) => `- ${s}`));

  const tools = [...new Set(cards.map((c) => c.tool ?? c.label))];
  const groups: Group[] = tools.map((tool) => {
    const mine = cards.filter((c) => (c.tool ?? c.label) === tool && c.total !== null);
    const mid = (values: (number | undefined)[]) => (values.every((v) => v !== undefined) && values.length ? median(values as number[]) : undefined);
    return { tool, runs: mine.length, total: mine.length ? median(mine.map((c) => c.total!)) : 0, usd: mid(mine.map((c) => c.cost?.usd)), minutes: mid(mine.map((c) => c.cost?.minutes)) };
  });
  out.push('', '## Verdict', '');
  if (groups.some((g) => g.runs > 1)) out.push(...groups.map((g) => `- ${g.tool}: median of ${g.runs} runs — total ${g.total}, ${show(g.usd)} USD, ${show(g.minutes)} minutes`), '');
  const sorted = [...groups].sort((x, y) => y.total - x.total);
  for (let i = 0; i < sorted.length; i++) for (let j = i + 1; j < sorted.length; j++) out.push(`- ${verdict(sorted[i], sorted[j], rubric.compare)}`);
  const few = groups.filter((g) => g.runs < rubric.compare.min_runs);
  if (few.length) out.push('', `⚠ ${few.map((g) => `${g.tool} has ${g.runs} run${g.runs === 1 ? '' : 's'}`).join(', ')}: the gap can be the noise of the tool. A verdict needs ${rubric.compare.min_runs} runs of each tool.`);
  out.push('', `Limits: the same outcome is a gap of ${rubric.compare.same} points or less; far better is ${rubric.compare.far} points or more; a little more is at most ${rubric.compare.little} times.`, '');
  const text = out.join('\n');
  if (outFile) write(outFile, text);
  return text;
}
