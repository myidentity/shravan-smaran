// A finger that lands twice must not press what has just come under it. A button that appeared unasked, or where the
// last press was, takes no press for a moment; the press is dropped, not kept.

export const MOMENT = 800;

const born = new WeakMap();
let last = null; // where and when the last press was that counted

export function appeared(button, asked) {
  born.set(button, { at: performance.now(), asked });
}

export function pressed(button) {
  last = button.getBoundingClientRect();
}

export function tooEarly(button) {
  const birth = born.get(button);
  if (!birth || performance.now() - birth.at >= MOMENT) return false;
  return !birth.asked || (last !== null && overlap(last, button.getBoundingClientRect()));
}

const overlap = (a, b) => a.left < b.right && b.left < a.right && a.top < b.bottom && b.top < a.bottom;
