// The sentence that is being said, with its neighbours, in the room there is on this phone: what has no room gives way, the
// neighbours first, then the size of the letters.

const LEANS = ".wall :is(.lean, .person)"; // whoever leans on the wall, one or many
const DRAWN = `${LEANS}, .wall :is(.stands, .heard)`; // and the book that stands there
const SMALLER = ".of-another"; // the first screen of another book than the first: what that one is takes a row more
const SMALLEST = 0.5; // of their size: smaller than this they are not drawn at all
const LEVELS = 5; // 0: everything; 1: without the one after; 2: alone; 3 and 4: in smaller letters
const known = new Map(); // what stands there: the level at which it fits
let level = 0;
let most = LEVELS; // so many has what stands there now

/** How much gives way now, for the screen that is being written. `levels`: where there is another number of steps. */
export function levelOf(key, levels = LEVELS) {
  most = levels;
  return (level = known.get(key) ?? 0);
}

/** What was measured is no longer true: the letters have come, or the window has changed. */
export const forget = () => known.clear();

/** Draws, looks whether the sentence fits, and draws again with less until it does. */
export function fit(draw) {
  draw();
  for (let tries = 0; tries < most; tries++) {
    const words = document.querySelector(".field[data-fits]");
    if (!words) return;
    if (level === most - 1 || !overflows(words)) return void known.set(words.dataset.fits, level);
    known.set(words.dataset.fits, level + 1);
    draw();
  }
}

/** When the wall is so high that whoever leans on it has no room below the tree, or below the board on the sheet of a club, or the roots hang into it, neither is drawn:
 * `crowded` on the page's own place says so. Of another book than the first both are drawn smaller before they go. */
export function clear(app) {
  app.classList.remove("crowded");
  app.style.removeProperty("--smaller");
  const drawn = () => [...app.querySelectorAll(DRAWN)].map((each) => each.getBoundingClientRect()).filter(({ height }) => height > 0);
  const edge = app.querySelector(".crown .edge")?.getBoundingClientRect().bottom, wall = app.querySelector(".wall")?.getBoundingClientRect().top;
  let tops = drawn();
  if (tops.length && app.querySelector(SMALLER)) {
    const has = wall - edge + 6, needs = Math.max(...tops.map(({ top }) => wall - top));
    if (has < needs && has >= SMALLEST * needs) app.style.setProperty("--smaller", (has / needs).toFixed(3));
    tops = drawn();
  }
  const board = app.querySelector(".one-club .plank")?.getBoundingClientRect().bottom;
  app.classList.toggle("crowded", tops.some(({ top }) => top < edge - 8 || top < board) || wall < rootsEnd());
}

/** The words stand below the roots, wherever these swing, and above the one who listens; those of a card stand in it whole. */
function overflows(field) {
  const card = field.querySelector(".runs, .turned .text");
  if (card) return card.scrollHeight > card.clientHeight + 1;
  if (field.closest(".sheet")) return crowdsThePicture(field);
  if (field.closest(".in-mid-night")) return isTooHigh(field.closest(".phone"));
  if (field.closest(".talk") && !field.querySelector(".board")) return standTooHigh(field.closest(".phone"));
  const boxes = [...field.children].map((each) => each.getBoundingClientRect());
  if (!boxes.length) return false;
  const heads = [...document.querySelectorAll(LEANS)].map((each) => each.getBoundingClientRect()).filter(({ height }) => height > 0);
  const low = Math.min(field.getBoundingClientRect().bottom, ...heads.map(({ top }) => top)); // small faces on the wall itself are lower than its edge
  return boxes[0].top < rootsEnd() || boxes.at(-1).bottom > low;
}

/** "Where were we?": the wall has grown into the tree, or has pushed the places at the foot off the phone. */
function isTooHigh(phone) {
  const wall = phone.querySelector(".wall").getBoundingClientRect().top, edge = phone.querySelector(".crown .edge").getBoundingClientRect().bottom;
  return wall < edge - 8 || phone.lastElementChild.getBoundingClientRect().bottom > innerHeight + 1;
}

/** A talk in which no board hangs, and what somebody said stands on the wall: whoever leans there or stands on the steps is behind the tree. */
function standTooHigh(phone) {
  const edge = phone.querySelector(".crown .edge").getBoundingClientRect().bottom;
  const tops = (what) => [...phone.querySelectorAll(what)].map((each) => each.getBoundingClientRect()).filter(({ height }) => height > 0).map(({ top }) => top);
  return Math.min(innerHeight, ...tops(".wall .person, .riser .person")) < edge - 8 || Math.min(...tops(".wall, .riser")) < rootsEnd();
}

/** On the book's sheet the words leave the picture its room: as much of it is seen above the panel as the sheet of styles wishes
 * (`--picture-wish`, a part of its width); and where no picture stands they only keep above the panel. */
function crowdsThePicture(field) {
  const sheet = field.closest(".sheet");
  const wall = sheet.querySelector(".wall").getBoundingClientRect().top;
  const room = sheet.querySelector(".moment");
  if (!room?.querySelector(".pic")) return field.getBoundingClientRect().bottom > wall + 0.5;
  const wish = parseFloat(getComputedStyle(sheet).getPropertyValue("--picture-wish")) || 0;
  return wall - room.getBoundingClientRect().top < wish * sheet.clientWidth;
}

/** Where the longest root ends when it hangs down: a lamp is drawn on a field of 390 by 100. */
function rootsEnd() {
  const voice = document.querySelector(".crown .voice");
  if (!voice) return 0;
  const { top, width } = voice.getBoundingClientRect();
  const lamps = [...voice.querySelectorAll(".lamp")].map((lamp) => Number(lamp.getAttribute("cy")) + Number(lamp.getAttribute("r")));
  return top + (Math.max(...lamps) * width) / 390;
}
