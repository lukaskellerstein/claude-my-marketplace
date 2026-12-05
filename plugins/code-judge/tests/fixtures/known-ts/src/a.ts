import { b } from './b.ts';

// One function with a complexity of 7: if, for, if, &&, else if, ||.
export function seven(x: number, y: number): number {
  if (x > 0) {
    for (let i = 0; i < y; i++) {
      if (i % 2 === 0 && x > 3) {
        return i;
      } else if (i > 10 || y < 0) {
        return -1;
      }
    }
  }
  return b(x);
}
