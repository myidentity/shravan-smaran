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
    const words = document.querySelector(".field[data-fits]");
    if (!words) return;
    if (level === LEVELS - 1 || !overflows(words)) return void known.set(words.dataset.fits, level);
    known.set(words.dataset.fits, level + 1);
    draw();
  }
}

/** The words stand below the roots, wherever these swing, and above the one who listens. */
function overflows(field) {
  const boxes = [...field.children].map((each) => each.getBoundingClientRect());
  if (!boxes.length) return false;
  const figure = document.querySelector(".wall .lean")?.getBoundingClientRect();
  const low = figure?.height ? figure.top : field.getBoundingClientRect().bottom;
  return boxes[0].top < rootsEnd() || boxes.at(-1).bottom > low;
}

/** Where the longest root ends when it hangs down: a lamp is drawn on a field of 390 by 100. */
function rootsEnd() {
  const voice = document.querySelector(".crown .voice");
  const { top, width } = voice.getBoundingClientRect();
  const lamps = [...voice.querySelectorAll(".lamp")].map((lamp) => Number(lamp.getAttribute("cy")) + Number(lamp.getAttribute("r")));
  return top + (Math.max(...lamps) * width) / 390;
}
