// The nights of the book as moons, and the four signs of a day. Made from numbers and fixed words only.

import { dots, svg } from "../alone/parts.js";
import { html } from "../html.js";

// ---- the four of a day, signs on a square of 24
export const TIMES = {
  way: '<rect x="4" y="8" width="16" height="11.500" rx="2.500"/><path d="M9 8V6a1.500 1.500 0 0 1 1.500-1.500h3A1.500 1.500 0 0 1 15 6v2M4 13h16"/>',
  dinner: '<path class="full" d="M4 12h16c0 4.500-3 7.500-8 7.500S4 16.500 4 12z"/><path d="M9 8.500c-1-1.500 1-2 0-4M14 8.500c-1-1.500 1-2 0-4"/>',
  sleep: '<path class="full" d="M19.500 14.500A8 8 0 0 1 9.500 4.500a8 8 0 1 0 10 10z"/>',
  any: '<circle cx="12" cy="12" r="8"/><path d="M12 7.500V12l3 2"/>',
};
export const timeSign = (name) => html([svg("0 0 24 24", TIMES[name], "sign")]);

// ---- a night is a moon
const strings = [[22, 74], [32, 82], [90, 80], [100, 72]].map(([x, y]) => `<rect x="${x - 1.5}" y="40" width="3" height="${y - 40}" rx="1.500"/>`).join("");
/** What the night told stands in it: the banyan. `glow` is the cream of a light, in both looks. */
const BANYAN = `<path d="M0 92c36-12 84-12 120 0v30H0z" fill="var(--ground)"/><path d="M50 40c4 22 2 42-10 62h42c-12-20-14-40-10-62z" fill="var(--bark)"/>
  <path d="M57 60c0 14-1 26-5 36M65 60c0 14 1 26 5 36" stroke="var(--tree)" stroke-width="2" fill="none" stroke-linecap="round"/><g fill="var(--bark)">${strings}</g>
  <g fill="var(--tree)">${dots([[18, 44, 13], [34, 34, 16], [52, 28, 16], [70, 28, 16], [88, 34, 16], [103, 45, 12]])}<rect x="20" y="36" width="82" height="16"/>${dots([[30, 50], [48, 52], [66, 53], [84, 51]], 10)}</g>
  <g fill="var(--fig)">${dots([[38, 62], [57, 64], [94, 60]], 3)}</g>`;
/** `which`: the number of the night, for two moons on one page. */
export const moonRead = (which = 1) => html([svg("0 0 120 120", `<clipPath id="moon-${which}"><circle cx="60" cy="60" r="56"/></clipPath><circle cx="60" cy="60" r="58" fill="var(--glow)"/><g clip-path="url(#moon-${which})">${BANYAN}</g>`, "moon")]);
/** Not here yet: only its edge. */
export const moonToCome = () => html([svg("0 0 120 120", '<circle cx="60" cy="60" r="56" fill="var(--free)" stroke="var(--free-edge)" stroke-width="3" stroke-dasharray="1 7.500" stroke-linecap="round"/>', "moon")]);
