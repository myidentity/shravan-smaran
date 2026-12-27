// The nights of the book as moons, and the four signs of a day. Made from numbers and fixed words only.

import { dots, svg } from "../alone/parts.js";
import { html } from "../html.js";
import { MOONS } from "../shelf/covers_india.js";

// ---- the four of a day, signs on a square of 24
export const TIMES = {
  way: '<rect x="4" y="8" width="16" height="11.500" rx="2.500"/><path d="M9 8V6a1.500 1.500 0 0 1 1.500-1.500h3A1.500 1.500 0 0 1 15 6v2M4 13h16"/>',
  dinner: '<path class="full" d="M4 12h16c0 4.500-3 7.500-8 7.500S4 16.500 4 12z"/><path d="M9 8.500c-1-1.500 1-2 0-4M14 8.500c-1-1.500 1-2 0-4"/>',
  sleep: '<path class="full" d="M19.500 14.500A8 8 0 0 1 9.500 4.500a8 8 0 1 0 10 10z"/>',
  any: '<circle cx="12" cy="12" r="8"/><path d="M12 7.500V12l3 2"/>',
};
export const timeSign = (name) => html([svg("0 0 24 24", TIMES[name], "sign")]);

// ---- a night is a moon, and waxes with it: a young one waits, the larger part of it is lit once she has begun, and it is full when she has heard the end. What the night told stands in
// the full one alone: before that it would tell something that she has not come to. `glow` is the cream of a light, in both looks.
const strings = [[22, 74], [32, 82], [90, 80], [100, 72]].map(([x, y]) => `<rect x="${x - 1.5}" y="40" width="3" height="${y - 40}" rx="1.500"/>`).join("");
const BANYAN = `<path d="M0 92c36-12 84-12 120 0v30H0z" fill="var(--ground)"/><path d="M50 40c4 22 2 42-10 62h42c-12-20-14-40-10-62z" fill="var(--bark)"/>
  <path d="M57 60c0 14-1 26-5 36M65 60c0 14 1 26 5 36" stroke="var(--tree)" stroke-width="2" fill="none" stroke-linecap="round"/><g fill="var(--bark)">${strings}</g>
  <g fill="var(--tree)">${dots([[18, 44, 13], [34, 34, 16], [52, 28, 16], [70, 28, 16], [88, 34, 16], [103, 45, 12]])}<rect x="20" y="36" width="82" height="16"/>${dots([[30, 50], [48, 52], [66, 53], [84, 51]], 10)}</g>
  <g fill="var(--fig)">${dots([[38, 62], [57, 64], [94, 60]], 3)}</g>`;
/** The red light turns on its hill over the sea. */
const LIGHTHOUSE = `<g fill="var(--fig)" opacity=".55"><path d="M58 29 0 6v36z"/><path d="M62 29 120 12v34z"/></g><path d="M0 84c12-5 20 4 32 0s20-4 32 0 20 4 32 0 16-3 24 0v38H0z" fill="var(--ground)"/>
  <path d="M26 92c4-19 18-28 34-28s30 9 34 28c-20 5-48 5-68 0z" fill="var(--bark)"/><path d="M51 68 54.500 37h11L69 68z" fill="var(--tree)"/><path d="M52.900 50h14.200l1 9H51.900z" fill="var(--fig)"/>
  <rect x="49.500" y="34" width="21" height="4.500" rx="2" fill="var(--tree)"/><rect x="54" y="23" width="12" height="11" fill="var(--cover)"/><path d="M51 23.500 60 13l9 10.500z" fill="var(--tree)"/>`;
/** By the number of the night, of the first book; those of the others stand with their covers. One without a picture of its own has a plain moon. */
const TOLD = { 1: BANYAN, 2: LIGHTHOUSE };
const LIT = { not_begun: 34, inside: -22 }; // how far the shadow reaches over the middle to the lit side

const moon = (inside, how) => html([svg("0 0 120 120", inside, `moon ${how}`)]);
/** `number`: of the night, `book`: the `id` of its book, or null for the first one, both also for two moons on one page; `stage`: how far she is in it. */
export function moonOf(number, stage, book = null) {
  if (stage === "finished") {
    const own = book ? `${book}-${number}` : number, told = book ? MOONS[book]?.[number] : TOLD[number];
    return moon(`<clipPath id="moon-${own}"><circle cx="60" cy="60" r="56"/></clipPath><circle cx="60" cy="60" r="58" fill="var(--glow)"/><g clip-path="url(#moon-${own})">${told ?? ""}</g>`, "full");
  }
  const shadow = LIT[stage];
  return moon(`<circle cx="60" cy="60" r="57" fill="var(--free)" stroke="var(--glow)" stroke-width="2.500"/><path d="M60 3a57 57 0 0 1 0 114A${Math.abs(shadow)} 57 0 0 ${shadow > 0 ? 0 : 1} 60 3z" fill="var(--glow)"/>`, stage === "inside" ? "waxing" : "young");
}
/** Not here yet: only its edge. */
export const moonToCome = () => moon('<circle cx="60" cy="60" r="56" fill="var(--free)" stroke="var(--free-edge)" stroke-width="3" stroke-dasharray="1 7.500" stroke-linecap="round"/>', "to-come");
