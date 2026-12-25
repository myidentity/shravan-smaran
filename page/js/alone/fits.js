// The sentence that is being said, with its neighbours, in the room there is on this phone: what has no room gives way, the
// neighbours first, then the size of the letters.

const LEVELS = 5; // 0: everything; 1: without the one after; 2: alone; 3 and 4: in smaller letters
const known = new Map(); // what stands there: the level at which it fits
let level = 0;

/** How much gives way now, for the screen that is being written. */
export const levelOf = (key) => (level = known.get(key) ?? 0);

/** What was measured is no longer true: the letters have come, or the window has changed. */
export const forget = () => known.clear();

/** Draws, looks whether the sentence fits, and draws again with less until it does. */
export function fit(draw) {
  draw();
  for (let tries = 0; tries < LEVELS; tries++) {
    const words = document.querySelector(".words[data-fits]");
    if (!words) return;
    if (level === LEVELS - 1 || !overflows(words)) return void known.set(words.dataset.fits, level);
    known.set(words.dataset.fits, level + 1);
    draw();
  }
}

/** The one who listens stands in front of the field's foot; the roots hang from its top. */
function overflows(field) {
  const box = field.getBoundingClientRect();
  const style = getComputedStyle(field);
  const inside = [...field.querySelectorAll("p")].map((p) => p.getBoundingClientRect());
  if (!inside.length) return false;
  return inside[0].top < box.top + parseFloat(style.paddingTop) - 1 || inside.at(-1).bottom > box.bottom - parseFloat(style.paddingBottom) + 1;
}
