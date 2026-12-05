// The script measures a fixture with known answers, and gives exactly those numbers.
import assert from 'node:assert/strict';
import { appendFileSync, writeFileSync } from 'node:fs';
import { join } from 'node:path';
import { test } from 'node:test';
import { FIXTURES, cj, fixtureCopy } from './helpers.mjs';

const measure = (name) => JSON.parse(cj(['metrics', join(FIXTURES, name)]).out);

test('TypeScript: complexity 7, two copies of 12 lines, one import cycle, one dependency that no file uses', (t) => {
  const m = measure('known-ts');
  if (m.na.length) return t.skip(`a tool did not run: ${m.na[0]}`);
  const u = m.units['.'];
  assert.equal(u.files, 5);
  assert.equal(u.testFiles, 1);
  assert.deepEqual([u.maxComplexity.value, u.maxComplexity.file, u.maxComplexity.name], [7, 'src/a.ts', 'seven']);
  assert.equal(u.maxCognitive.value, 11);
  assert.deepEqual(u.copies.map((c) => c.lines), [12, 12]);
  assert.equal(u.copiedShare, 38.7);
  assert.deepEqual(u.importCycles, [['src/a.ts', 'src/b.ts']]);
  assert.deepEqual(u.unusedDependencies, ['left-pad']);
});

test('Python: complexity 7, cognitive complexity 9, one copy of 12 lines, one dependency that no file uses', (t) => {
  const m = measure('known-py');
  if (m.na.length) return t.skip(`a tool did not run: ${m.na[0]}`);
  const u = m.units['.'];
  assert.deepEqual([u.maxComplexity.value, u.maxComplexity.name], [7, 'seven']);
  assert.deepEqual([u.maxCognitive.value, u.maxCognitive.name], [9, 'seven']);
  assert.deepEqual(u.copies.map((c) => c.lines), [12]);
  assert.deepEqual(u.unusedDependencies, ['requests']);
  assert.equal(u.importCycles, null, 'import cycles are n/a for Python in version 1');
});

test('Go: complexity 7, and no import cycle is possible', (t) => {
  const m = measure('known-go');
  const u = m.units['.'];
  if (!u.maxComplexity) return t.skip('lizard did not run');
  assert.deepEqual([u.maxComplexity.value, u.maxComplexity.name], [7, 'seven']);
  assert.deepEqual(u.importCycles, []);
  assert.equal(u.testFiles, 1);
});

test('the map names three units with the right kinds, adapters and stack; a workspace root is no unit', () => {
  const units = JSON.parse(cj(['map', join(FIXTURES, 'three-units')]).out).units;
  assert.deepEqual(units.map((u) => [u.path, u.adapter, u.kind, u.stack.language]), [
    ['api', 'go', 'api', 'Go'],
    ['service', 'python', 'service', 'Python'],
    ['ui', 'node', 'ui', 'TypeScript'],
  ]);
  assert.ok(units.find((u) => u.path === 'ui').stack.frameworks.includes('react'));
  assert.equal(Math.round(units.reduce((sum, u) => sum + u.share, 0)), 1);
});

test('the places for the breaks: the same tree gives the same places, and a change in one file does not move the others', () => {
  const dir = fixtureCopy('known-ts');
  const pick = () => JSON.parse(cj(['places', dir]).out);
  const first = pick();
  assert.deepEqual(pick(), first);
  assert.ok(first.places.length > 0 && first.places.every((p) => !p.file.includes('test')));
  appendFileSync(join(dir, 'src/c.ts'), '\nexport const added = 12345;\n');
  const key = (p) => `${p.file}:${p.line}:${p.text}`;
  const elsewhere = (list) => list.filter((p) => p.file !== 'src/c.ts').map(key);
  const before = elsewhere([...first.places, ...first.spare]);
  const after = new Set(elsewhere([...pick().places, ...pick().spare]));
  // A new candidate can take a seat, but no pick in another file changes its line or its text.
  assert.ok(before.filter((k) => after.has(k)).length >= before.length - 1);
});

test('the places for the breaks: no line inside a docstring or a block comment', () => {
  const py = fixtureCopy('known-py');
  writeFileSync(join(py, 'app', 'doc.py'), ['def limit(n):', '    """Give the limit.', '', '    if n > 10 then return 10, else return n', '    """', '    if n > 10:', '        return 10', '    return n', ''].join('\n'));
  const all = JSON.parse(cj(['places', py]).out);
  const inDoc = [...all.places, ...all.spare].filter((p) => p.file === 'app/doc.py');
  assert.ok(inDoc.every((p) => p.line >= 6), `a place in the docstring: ${JSON.stringify(inDoc.map((p) => p.line))}`);
  const ts = fixtureCopy('known-ts');
  writeFileSync(join(ts, 'src', 'doc.ts'), ['/*', ' if (n > 10) return 10;', ' return n > 3;', '*/', 'export const limit = (n: number) => (n > 10 ? 10 : n);', ''].join('\n'));
  const picked = JSON.parse(cj(['places', ts]).out);
  assert.ok([...picked.places, ...picked.spare].filter((p) => p.file === 'src/doc.ts').every((p) => p.line === 5));
});

test('the doc scan finds a dead path, a dead script and a dead env name', () => {
  const scan = JSON.parse(cj(['docscan', join(FIXTURES, 'known-ts')]).out);
  assert.deepEqual(scan.references.dead.map((d) => d.type).sort(), ['env name', 'path', 'script']);
  assert.equal(scan.references.checked, 5);
  const units = JSON.parse(cj(['docscan', join(FIXTURES, 'three-units')]).out);
  assert.deepEqual(units.unitsNotNamed, ['service']);
});
