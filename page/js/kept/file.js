// The picture as a file, made on this phone from the page's own letters and drawings. Nothing of it comes to the server.

import { asImage, backdrop, canopy, holding, inLight } from "./drawings.js";
import { HIGH, WIDE, lettersOf, paint } from "./picture.js";

const WAITS = 3000; // milliseconds for the page's letters; then the phone's own are taken
const MOST = 1_000_000; // bytes: what every messenger takes
const SMALLER = 2 / 3; // 720 x 1080, for a file that would be larger

const DRAWINGS = {
  ground: () => inLight(backdrop(), WIDE, HIGH), plain: () => inLight(backdrop({ boy: false }), WIDE, HIGH), canopy: () => inLight(canopy(), WIDE, 360), her: () => inLight(holding(), 331, 381),
};
let coming = null; // the drawings are made once for a page

const drawings = () => (coming ??= Promise.all(Object.entries(DRAWINGS).map(async ([name, draw]) => {
  const image = new Image();
  image.src = asImage(draw());
  await image.decode(); // one that is not ready is drawn as nothing, without a word
  return [name, image];
})).then(Object.fromEntries).catch((problem) => {
  coming = null; // then it may be tried again
  throw problem;
}));

/** True when every letter of it is there, false when one of the fonts does not come at all. */
const letters = async (what) => {
  const all = await Promise.allSettled(lettersOf(what).map(([font, words]) => document.fonts.load(font, words)));
  return all.every(({ status }) => status === "fulfilled");
};

/** Makes the picture: {blob, later}. `what`: see `paint`. `later` is null, or, when the page's letters have not come in time and the phone's own stand there, a promise that is true
 * once they have come: then it is to be made anew. */
export async function makePicture(what) {
  const asked = letters(what);
  const tooLate = new Promise((resolve) => setTimeout(resolve, WAITS, "too late"));
  const [images, first] = await Promise.all([drawings(), Promise.race([asked, tooLate])]);
  return { blob: png(what, images), later: first === "too late" ? asked : null };
}

function png(what, images) {
  const large = drawnAt(1, what, images);
  if (large && large.size <= MOST) return large;
  const small = drawnAt(SMALLER, what, images);
  if (!small) throw new Error("this phone makes no picture");
  return small;
}

function drawnAt(scale, what, images) {
  const canvas = Object.assign(document.createElement("canvas"), { width: WIDE * scale, height: HIGH * scale });
  const ctx = canvas.getContext("2d");
  ctx.scale(scale, scale);
  paint(ctx, what, images);
  return asFile(canvas.toDataURL("image/png"));
}

/** `canvas.toBlob` would give it at once, but Chrome makes that one only in the time that is left over from everything else: measured, that was between 15 milliseconds and nearly seven
 * seconds. Null where the phone has no room for a canvas: then the address is empty. */
function asFile(address) {
  const [kind, inside] = address.split(",");
  if (!inside) return null;
  return new Blob([Uint8Array.from(atob(inside), (letter) => letter.charCodeAt(0))], { type: kind.slice("data:".length, kind.indexOf(";")) });
}
