// Small helpers that every command uses: files, YAML, shell calls, hashes, globs.
import { spawnSync } from 'node:child_process';
import { createHash } from 'node:crypto';
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { parseDocument } from 'yaml';

/** The plugin folder: the built script is scripts/code-judge.mjs. */
export const PLUGIN = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');

export class JudgeError extends Error {}

/** Stop with a message for the person. The CLI prints it and exits 2. */
export function die(message: string): never {
  throw new JudgeError(message);
}

export const exists = (p: string) => fs.existsSync(p);
export const read = (p: string) => fs.readFileSync(p, 'utf8');
export const readJson = <T = any>(p: string): T => JSON.parse(read(p));
/**
 * YAML is a superset of JSON, so this reads both. Agents write either. An agent often closes a list on a line of its
 * own, one step too far to the left, and a YAML parser refuses that. So a line that only closes brackets moves to
 * the end of the line before it.
 */
export function readYaml<T = any>(p: string): T {
  const text = read(p).replace(/\n[ \t]*((?:[\]}][ \t,]*)+)(?=\n|$)/g, ' $1');
  const doc = parseDocument(text);
  if (doc.errors.length) throw new JudgeError(`${p} is not YAML: ${doc.errors[0].message.split('\n')[0]}`);
  return doc.toJS() as T;
}
export const readIf = <T = any>(p: string): T | undefined => (exists(p) ? readYaml<T>(p) : undefined);

export function write(p: string, text: string): void {
  fs.mkdirSync(path.dirname(p), { recursive: true });
  fs.writeFileSync(p, text);
}
export const writeJson = (p: string, value: unknown) => write(p, JSON.stringify(value, null, 2) + '\n');

export const home = (p: string) => (p.startsWith('~') ? path.join(os.homedir(), p.slice(1)) : p);
export const posix = (p: string) => p.split(path.sep).join('/');
export const sha = (text: string) => createHash('sha256').update(text).digest('hex');
export const slug = (s: string) => s.replace(/[^a-zA-Z0-9]+/g, '-').replace(/^-|-$/g, '') || 'root';
export const round1 = (n: number) => Math.round(n * 10) / 10;
/** The points of a line keep two decimals, so that a sum of lines is not a sum of rounding errors. */
export const round2 = (n: number) => Math.round(n * 100) / 100;
export const clamp = (n: number, lo: number, hi: number) => Math.min(hi, Math.max(lo, n));

/** The middle value. With an even count, the lower of the two middle values: a judge never gains from a tie. */
export function median(values: number[]): number {
  const sorted = [...values].sort((a, b) => a - b);
  return sorted[Math.floor((sorted.length - 1) / 2)];
}

export interface ShResult {
  code: number;
  out: string;
  err: string;
  ms: number;
  timedOut: boolean;
}

/** Run a shell command line and wait. `timeout` is in seconds. Never throws: a failed command is a result. */
export function sh(command: string, opts: { cwd?: string; timeout?: number; env?: Record<string, string | undefined> } = {}): ShResult {
  const started = Date.now();
  const r = spawnSync(command, {
    cwd: opts.cwd,
    shell: true,
    encoding: 'utf8',
    timeout: (opts.timeout ?? 300) * 1000,
    maxBuffer: 256 * 1024 * 1024,
    env: { ...process.env, CI: '1', NO_COLOR: '1', ...opts.env },
    killSignal: 'SIGKILL',
  });
  const timedOut = (r.error as NodeJS.ErrnoException | undefined)?.code === 'ETIMEDOUT';
  return { code: r.status ?? (timedOut ? 124 : 1), out: r.stdout ?? '', err: (r.stderr ?? '') + (r.error && !timedOut ? String(r.error) : ''), ms: Date.now() - started, timedOut };
}

/** Quote one argument for a shell command line. */
export const q = (arg: string) => `'${arg.replace(/'/g, `'\\''`)}'`;

/** The last lines of a text, for an evidence file or a message. */
export const tail = (text: string, lines = 40) => text.trimEnd().split('\n').slice(-lines).join('\n');

/** Every file under `dir`, as posix paths relative to it. Folders named in `ignore` and links are skipped. */
export function walk(dir: string, ignore: Set<string>, rel = ''): string[] {
  const found: string[] = [];
  let entries: fs.Dirent[];
  try {
    entries = fs.readdirSync(path.join(dir, rel), { withFileTypes: true });
  } catch {
    return found;
  }
  for (const entry of entries.sort((a, b) => a.name.localeCompare(b.name))) {
    const child = rel ? `${rel}/${entry.name}` : entry.name;
    if (entry.isSymbolicLink()) continue;
    if (entry.isDirectory()) {
      if (!ignore.has(entry.name)) found.push(...walk(dir, ignore, child));
    } else if (entry.isFile()) found.push(child);
  }
  return found;
}

/** A glob of the rubric as a RegExp: `*` stays in one folder, `**` crosses folders. */
export function globToRegex(glob: string): RegExp {
  const body = glob
    .replace(/[.+^${}()|[\]\\]/g, '\\$&')
    .replace(/\*\*\/?/g, '\u0000')
    .replace(/\*/g, '[^/]*')
    .replace(/\?/g, '[^/]')
    .replace(/\u0000/g, '.*');
  return new RegExp(`^${body}$`, 'i');
}
export const matchAny = (rel: string, globs: string[]) => globs.some((g) => globToRegex(g).test(rel));

/** True for a file that holds text. A file with a zero byte in its first 4 KB is binary. */
export function isText(file: string): boolean {
  try {
    const fd = fs.openSync(file, 'r');
    const buffer = Buffer.alloc(4096);
    const n = fs.readSync(fd, buffer, 0, 4096, 0);
    fs.closeSync(fd);
    return !buffer.subarray(0, n).includes(0);
  } catch {
    return false;
  }
}

/** Copy the listed files of `from` into `to`, with their folders. */
export function copyFiles(from: string, to: string, files: string[]): void {
  for (const rel of files) {
    const target = path.join(to, rel);
    fs.mkdirSync(path.dirname(target), { recursive: true });
    fs.copyFileSync(path.join(from, rel), target);
  }
}

/**
 * Make a tree a git repo with one commit, as a person gets it from `git clone`. A test of the project can ask git
 * a question (is the data file ignored?), and with no repo that test fails for a reason that is not the project's.
 * The commit holds no history, so it says nothing about how the code was made.
 */
export function asRepo(dir: string): void {
  if (exists(path.join(dir, '.git'))) return;
  const git = `git -c user.name=code-judge -c user.email=code-judge@localhost -c commit.gpgsign=false -c core.hooksPath=/dev/null -c init.defaultBranch=main`;
  if (sh(`${git} init -q`, { cwd: dir }).code !== 0) return;
  // The files that the judge adds to the tree are no change of the project.
  fs.appendFileSync(path.join(dir, '.git', 'info', 'exclude'), 'tsconfig.code-judge.json\n');
  sh(`${git} add -A && ${git} commit -q --no-verify --allow-empty -m "the tree under judgment"`, { cwd: dir, timeout: 120 });
}

export const tempDir = (prefix: string) => fs.realpathSync(fs.mkdtempSync(path.join(os.tmpdir(), prefix)));

/** Lines of code: not blank, and not only a comment. One simple rule for every language. */
export function codeLines(text: string): number {
  let count = 0;
  let inBlock = false;
  for (const raw of text.split('\n')) {
    const line = raw.trim();
    if (inBlock) {
      if (line.includes('*/')) inBlock = false;
      continue;
    }
    if (!line) continue;
    if (line.startsWith('/*')) {
      if (!line.includes('*/')) inBlock = true;
      continue;
    }
    if (line.startsWith('//') || line.startsWith('#') || line.startsWith('*')) continue;
    count++;
  }
  return count;
}
