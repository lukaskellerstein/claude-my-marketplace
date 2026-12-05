import assert from 'node:assert/strict';
import { test } from 'node:test';
import { seven } from '../src/a.ts';

test('seven returns the first even index', () => {
  assert.equal(seven(5, 3), 0);
});
