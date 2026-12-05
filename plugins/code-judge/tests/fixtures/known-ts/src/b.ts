import { seven } from './a.ts';

// a.ts imports b.ts, and b.ts imports a.ts: one import cycle.
export function b(x: number): number {
  return x > 100 ? seven(x - 1, 2) : x;
}
