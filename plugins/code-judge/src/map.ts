// Step 0 of every score: the map of the repo. Units by their manifest, a kind and an adapter for each, the declared
// stack, and the share of each unit in the code that is not a test. The judge never guesses a structure.
import path from 'node:path';
import { EXTS, adapterOf, isCode, isTest } from './adapters.js';
import type { AdapterName, Kind, ResultFile, Unit } from './types.js';
import { codeLines, read, readJson } from './util.js';

const MANIFESTS: Record<string, AdapterName> = {
  'package.json': 'node',
  'pyproject.toml': 'python',
  'requirements.txt': 'python',
  'setup.py': 'python',
  'go.mod': 'go',
  'Cargo.toml': 'generic',
};

const UI = ['react', 'react-dom', 'vue', 'svelte', 'next', 'nuxt', '@angular/core', 'solid-js', 'preact', 'lit', 'astro', '@remix-run/react', 'streamlit', 'gradio', 'dash'];
const API = ['express', 'fastify', 'koa', 'hono', '@hono/node-server', '@nestjs/core', '@hapi/hapi', 'restify', 'fastapi', 'flask', 'django', 'starlette', 'aiohttp', 'sanic', 'falcon', 'litestar', 'github.com/gin-gonic/gin', 'github.com/labstack/echo', 'github.com/gofiber/fiber', 'github.com/go-chi/chi', 'github.com/gorilla/mux'];
const CLI = ['commander', 'yargs', 'oclif', 'cac', 'click', 'typer', 'github.com/spf13/cobra', 'github.com/urfave/cli'];
const DATA = ['pg', 'mysql2', 'sqlite3', 'better-sqlite3', 'mongodb', 'mongoose', 'redis', 'ioredis', 'prisma', '@prisma/client', 'drizzle-orm', 'typeorm', 'sequelize', 'knex', 'kysely', 'sqlalchemy', 'psycopg', 'psycopg2', 'psycopg2-binary', 'asyncpg', 'pymongo', 'peewee', 'gorm.io/gorm', 'github.com/jackc/pgx', 'github.com/mattn/go-sqlite3', 'github.com/lib/pq', 'go.mongodb.org/mongo-driver'];

export const isInfraFile = (rel: string): boolean => {
  const name = path.posix.basename(rel);
  return /^(Dockerfile|Containerfile)(\..+)?$/.test(name) || /\.dockerfile$/i.test(name) || /^(docker-)?compose(\..+)?\.ya?ml$/.test(name) || name === 'Chart.yaml' || name.endsWith('.tf');
};

/** The direct dependencies that a manifest names. */
export function dependencies(adapter: AdapterName, dir: string, includeDev = true): string[] {
  try {
    if (adapter === 'node') {
      const p = readJson(path.join(dir, 'package.json'));
      return Object.keys({ ...p.dependencies, ...(includeDev ? p.devDependencies : {}) });
    }
    if (adapter === 'python') {
      const names = new Set<string>();
      const clean = (s: string) => s.trim().replace(/^["']|["'],?$/g, '').split(/[\s<>=!~;[@]/)[0].toLowerCase();
      for (const file of ['requirements.txt', 'pyproject.toml']) {
        let text = '';
        try {
          text = read(path.join(dir, file));
        } catch {
          continue;
        }
        if (file === 'requirements.txt') {
          for (const line of text.split('\n')) if (line.trim() && !/^\s*(#|-)/.test(line)) names.add(clean(line));
        } else {
          const block = /^dependencies\s*=\s*\[([\s\S]*?)\]/m.exec(text)?.[1] ?? '';
          for (const item of block.split('\n')) if (/["']/.test(item)) names.add(clean(item));
        }
      }
      names.delete('');
      return [...names];
    }
    if (adapter === 'go') {
      const text = read(path.join(dir, 'go.mod'));
      return [...text.matchAll(/^\s*(?:require\s+)?([\w.\-/]+\.[\w.\-/]+)\s+v[\w.\-+]+(?!.*\/\/ indirect)\s*$/gm)].map((m) => m[1]);
    }
  } catch {
    /* no manifest that can be read: no dependencies */
  }
  return [];
}

function kindOf(adapter: AdapterName, dir: string, files: string[], deps: string[]): Kind {
  const hit = (list: string[]) => deps.some((d) => list.some((known) => d === known || d.startsWith(`${known}/`)));
  const signs = new Set<Kind>();
  if (hit(UI)) signs.add('ui');
  if (hit(API)) signs.add('api');
  if (adapter === 'node') {
    const p = readJson(path.join(dir, 'package.json'));
    if (p.bin) signs.add('cli');
    if (!signs.size) return p.scripts?.start ? 'service' : p.main || p.exports ? 'library' : hit(CLI) ? 'cli' : 'unknown';
  } else if (adapter === 'python') {
    let text = '';
    try {
      text = read(path.join(dir, 'pyproject.toml'));
    } catch {
      /* a requirements.txt project */
    }
    if (/^\[project\.scripts\]/m.test(text) || hit(CLI)) signs.add('cli');
    if (!signs.size) return files.some((f) => path.posix.basename(f) === '__main__.py') ? 'service' : 'library';
  } else if (adapter === 'go') {
    const mains = files.filter((f) => f.endsWith('.go') && !f.endsWith('_test.go') && /^package main\b/m.test(read(path.join(dir, f))));
    if (!mains.length) return 'library';
    if (mains.some((f) => /"net\/http"/.test(read(path.join(dir, f))))) signs.add('api');
    if (hit(CLI)) signs.add('cli');
    if (!signs.size) return 'service';
  } else return 'unknown';
  // Signs that disagree: the kind is unknown, and the scorecard says so.
  return signs.size === 1 ? [...signs][0] : 'unknown';
}

function stackOf(adapter: AdapterName, dir: string, files: string[], deps: string[]): Unit['stack'] {
  const known = (list: string[]) => deps.filter((d) => list.some((k) => d === k || d.startsWith(`${k}/`)));
  const stack: Unit['stack'] = { language: 'unknown', frameworks: known([...UI, ...API, ...CLI]), data: known(DATA), dependencies: deps };
  try {
    if (adapter === 'node') {
      const p = readJson(path.join(dir, 'package.json'));
      stack.language = files.some((f) => /\.(ts|tsx|mts|cts)$/.test(f)) ? 'TypeScript' : 'JavaScript';
      stack.runtime = `Node${p.engines?.node ? ` ${p.engines.node}` : ''}`;
      if (files.some((f) => isCode(f) && /['"]node:sqlite['"]/.test(read(path.join(dir, f))))) stack.data.push('SQLite (node:sqlite)');
    } else if (adapter === 'python') {
      stack.language = 'Python';
      const requires = /^requires-python\s*=\s*["']([^"']+)/m.exec(read(path.join(dir, 'pyproject.toml')))?.[1];
      if (requires) stack.runtime = `Python ${requires}`;
    } else if (adapter === 'go') {
      stack.language = 'Go';
      const version = /^go\s+([\d.]+)/m.exec(read(path.join(dir, 'go.mod')))?.[1];
      if (version) stack.runtime = `Go ${version}`;
    } else {
      const exts = files.filter(isCode).map((f) => path.extname(f));
      stack.language = exts.sort((a, b) => exts.filter((e) => e === b).length - exts.filter((e) => e === a).length)[0] ?? 'unknown';
    }
  } catch {
    /* a manifest that is missing or broken: the stack stays as far as it got */
  }
  return stack;
}

const under = (file: string, unit: string) => unit === '.' || file === unit || file.startsWith(`${unit}/`);
/** The deepest unit that holds a file. */
export const unitOf = <T extends { path: string }>(file: string, units: T[]): T | undefined =>
  [...units].sort((a, b) => b.path.length - a.path.length).find((u) => under(file, u.path));
export const unitFiles = (unit: { path: string }, units: { path: string }[], files: string[]) =>
  files.filter((f) => unitOf(f, units)?.path === unit.path).map((f) => (unit.path === '.' ? f : f.slice(unit.path.length + 1)));

/** Build the map from the files of the clean copy. What a result file says wins over what the script finds. */
export function buildMap(root: string, files: string[], result?: ResultFile): Unit[] {
  const byDir = new Map<string, AdapterName[]>();
  for (const file of files) {
    const adapter = MANIFESTS[path.posix.basename(file)];
    if (!adapter) continue;
    const dir = path.posix.dirname(file);
    byDir.set(dir, [...(byDir.get(dir) ?? []), adapter]);
  }
  let found: { path: string; adapter: AdapterName }[] = [...byDir].map(([dir, adapters]) => {
    // Two manifests in one folder: the language with more code files there wins.
    const count = (a: AdapterName) => files.filter((f) => under(f, dir) && EXTS[a].includes(path.extname(f))).length;
    return { path: dir, adapter: [...new Set(adapters)].sort((a, b) => count(b) - count(a))[0] };
  });
  // A workspace root that only holds other units is not a unit.
  if (found.length > 1) {
    const kept = found.filter((u) => unitFiles(u, found, files).some((f) => EXTS[u.adapter].includes(path.extname(f)) || (u.adapter === 'generic' && isCode(f))));
    if (kept.length) found = kept;
  }
  // Infra files outside every unit: one infra unit for each top folder.
  for (const file of files.filter((f) => isInfraFile(f) && !unitOf(f, found))) {
    const top = file.includes('/') ? file.split('/')[0] : '.';
    if (!found.some((u) => u.path === top)) found.push({ path: top, adapter: 'generic' });
  }
  if (!found.length) {
    const code = files.filter(isCode).map(adapterOf);
    const top = (['node', 'python', 'go', 'generic'] as AdapterName[]).sort((a, b) => code.filter((x) => x === b).length - code.filter((x) => x === a).length)[0];
    found = [{ path: '.', adapter: code.length ? top : 'generic' }];
  }
  if (result?.units?.length) {
    found = result.units.map((named) => {
      const p = named.path.replace(/^\.\/|\/$/g, '') || '.';
      return found.find((u) => u.path === p) ?? { path: p, adapter: 'generic' as AdapterName };
    });
  }

  const units: Unit[] = found
    .sort((a, b) => a.path.localeCompare(b.path))
    .map((u) => {
      const dir = path.join(root, u.path);
      const own = unitFiles(u, found, files);
      const hasManifest = own.some((f) => !f.includes('/') && MANIFESTS[f] !== undefined);
      const deps = hasManifest ? dependencies(u.adapter, dir) : [];
      const code = own.filter(isCode);
      const lines = (list: string[]) => list.reduce((sum, f) => sum + codeLines(read(path.join(dir, f))), 0);
      const named = result?.units?.find((n) => (n.path.replace(/^\.\/|\/$/g, '') || '.') === u.path);
      const infraOnly = !hasManifest && !code.length && own.some((f) => isInfraFile(f));
      return {
        path: u.path,
        adapter: u.adapter,
        kind: named?.kind ?? (infraOnly ? 'infra' : hasManifest ? kindOf(u.adapter, dir, own, deps) : 'unknown'),
        stack: stackOf(u.adapter, dir, own, deps),
        codeLines: lines(code.filter((f) => !isTest(f))),
        testLines: lines(code.filter(isTest)),
        share: 0,
      };
    });
  const total = units.reduce((sum, u) => sum + u.codeLines, 0);
  for (const u of units) u.share = total ? u.codeLines / total : 1 / units.length;
  return units;
}
