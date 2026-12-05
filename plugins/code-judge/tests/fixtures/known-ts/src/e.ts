export function totalOnceMore(items: { price: number; count: number }[]): number {
  let sum = 0;
  for (const item of items) {
    if (item.count > 0) {
      sum += item.price * item.count;
    }
  }
  const tax = sum * 0.21;
  const shipping = sum > 1000 ? 0 : 99;
  const rounded = Math.round((sum + tax + shipping) * 100) / 100;
  return rounded;
}
