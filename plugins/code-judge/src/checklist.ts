// Works · Asked, task mode: does the product do what the task asked? The script decides every item that has an exact
// expected value or a limit. Two testers walk the rest, each alone. When they differ, a third tester decides.
import path from 'node:path';
import { type ChecklistItem, loadRun } from './types.js';
import { exists, read, readIf, sh, writeJson } from './util.js';

interface ItemResult {
  id: string;
  text: string;
  result: 'pass' | 'fail' | 'differ' | 'missing';
  by: 'script' | 'testers';
  note?: string;
  evidence?: string;
}

/** True for an item that the script can decide alone. */
export const scripted = (item: ChecklistItem) => (item.how === 'measure' && item.max !== undefined && !!item.metric) || (item.how !== 'browser' && item.how !== 'measure' && !!item.expect);

async function decide(item: ChecklistItem, clean: string, url: string | undefined, perf: Record<string, number | undefined>): Promise<{ ok: boolean; note: string }> {
  const e = item.expect ?? {};
  if (item.how === 'measure') {
    const value = perf[item.metric!];
    return value === undefined ? { ok: false, note: `${item.metric} was not measured` } : { ok: value <= item.max!, note: `${item.metric} is ${value}, the limit is ${item.max}` };
  }
  if (item.how === 'http') {
    if (!url) return { ok: false, note: 'the product does not run' };
    try {
      const response = await fetch(new URL(item.url ?? '/', url), { signal: AbortSignal.timeout(15000) });
      const body = await response.text();
      const ok = (e.status === undefined || response.status === e.status) && (e.body === undefined || new RegExp(e.body).test(body));
      return { ok, note: `status ${response.status}${e.body ? `, body ${new RegExp(e.body).test(body) ? 'matches' : 'does not match'} /${e.body}/` : ''}` };
    } catch (error) {
      return { ok: false, note: `no answer: ${String(error)}` };
    }
  }
  if (item.how === 'shell') {
    const r = sh(item.run ?? 'false', { cwd: clean, timeout: 300 });
    const ok = (e.exit === undefined || r.code === e.exit) && (e.stdout === undefined || new RegExp(e.stdout).test(r.out + r.err));
    return { ok, note: `exit ${r.code}` };
  }
  const file = path.join(clean, item.path ?? '');
  if (!exists(file)) return { ok: false, note: `${item.path} does not exist` };
  return { ok: e.contains === undefined || new RegExp(e.contains).test(read(file)), note: `${item.path} exists` };
}

export async function checklist(out: string): Promise<string> {
  const { run, P } = loadRun(out);
  if (!run.task) return 'project mode: no checklist';
  const url: string | undefined = readIf(P.pid)?.url;
  const perf = readIf(P.runs)?.perf ?? {};
  const testers = [1, 2, 3].map((n) => readIf<{ items?: { id: string; result: string; observed?: string; evidence?: string }[] }>(path.join(P.agents, `tester-${n}.yaml`))?.items);
  const items: ItemResult[] = [];
  for (const item of run.task.checklist) {
    if (scripted(item)) {
      const { ok, note } = await decide(item, P.clean, url, perf);
      items.push({ id: item.id, text: item.text, result: ok ? 'pass' : 'fail', by: 'script', note });
      continue;
    }
    const seen = testers.map((list) => list?.find((x) => String(x.id) === item.id));
    const verdict = (x?: { result: string }) => (x ? (x.result === 'pass' ? 'pass' : 'fail') : undefined);
    const [a, b, c] = seen.map(verdict);
    const result = !a || !b ? 'missing' : a === b ? a : (c ?? 'differ');
    const source = result === 'fail' ? seen.find((x) => verdict(x) === 'fail') : seen.find((x) => verdict(x) === result);
    items.push({ id: item.id, text: item.text, result, by: 'testers', note: source?.observed, evidence: source?.evidence });
  }
  const differ = items.filter((i) => i.result === 'differ').map((i) => i.id);
  const missing = items.filter((i) => i.result === 'missing').map((i) => i.id);
  const passed = items.filter((i) => i.result === 'pass').length;
  writeJson(P.checklist, { items, passed, total: items.length, differ, missing });
  return [
    `asked: ${passed} of ${items.length} pass`,
    ...items.filter((i) => i.result === 'fail').map((i) => `  fail ${i.id} — ${i.text}`),
    ...(differ.length ? [`THIRD TESTER for: ${differ.join(', ')}`] : []),
    ...(missing.length ? [`no result from two testers for: ${missing.join(', ')}`] : []),
  ].join('\n');
}
