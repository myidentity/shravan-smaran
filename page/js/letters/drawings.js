// What a club that writes needs beside the drawings of everybody: the letters (closed, open, still to come), the sign of the third way. The pencil is `pen` of parts.js.
// Made from numbers and fixed words only. WRITE goes into WAYS of `starting/drawings.js` as `letters`.

import { draw, svg } from "../alone/parts.js";
import { html } from "../html.js";
import { figure } from "../together/figures.js";

// the writer's small picture is the stamp
const stamp = (colour) => `<g transform="rotate(5 133 44)"><path d="M110 14h46v59h-46z" fill="var(--on-cover)" stroke="var(--on-cover)" stroke-width="7" stroke-dasharray="0 7" stroke-linecap="round"/>
    <rect x="113" y="17" width="40" height="53" fill="var(--stamp)"/><svg x="113" y="17" width="40" height="53" viewBox="18 2 86 114" preserveAspectRatio="xMidYMid slice"><svg width="120" height="138">${figure(colour).text}</svg></svg></g>`;
const EDGE = 'stroke="var(--leaf-edge)" stroke-width="2.500" stroke-linecap="round" stroke-linejoin="round"';
const rim = `<rect x="1.250" y="1.250" width="165.500" height="121.500" rx="8" fill="none" ${EDGE}/>`;
const folds = `<path d="M3 120 66 62M165 120 102 62" fill="none" ${EDGE}/>`;

/** Somebody has written, and it is still closed for this reader: a lock is the seal. Nothing in it says how long the letter is. */
export const closedLetter = (colour) => html([svg("0 0 168 124", `<rect width="168" height="124" rx="9" fill="var(--leaf)"/>${folds}<path d="M1.500 6 84 82 166.500 6" fill="var(--leaf)" ${EDGE}/>${rim}${stamp(colour)}
    <circle cx="84" cy="80" r="20" fill="var(--open)" stroke="var(--on-open)" stroke-width="2.500"/><svg x="71" y="66" width="26" height="26">${draw("sign", "lock").text}</svg>`, "envelope")]);

/** The same letter, open: its leaf stands out of it. */
export const openLetter = (colour) => html([svg("0 -36 168 160", `<path d="M2 8 84-32 166 8z" fill="var(--leaf-edge)" ${EDGE}/><rect x="14" y="-30" width="140" height="120" rx="6" fill="var(--leaf)" ${EDGE}/>
    <path d="M28-10h70M28 6h58M28 22h64" fill="none" stroke="var(--leaf-ink)" stroke-width="3.400" stroke-linecap="round" opacity=".55"/>
    <path d="M1.500 12v102a8 8 0 0 0 8 8h149a8 8 0 0 0 8-8V12L84 74z" fill="var(--leaf)" ${EDGE}/><path d="M3 119 70 64M165 119 98 64" fill="none" ${EDGE}/>${stamp(colour)}`, "envelope is-open")]);

/** A letter that is still to come. "pen": this reader can write it. */
export const letterToCome = (...is) => html([svg("0 0 168 124", `<rect class="kept-free" x="2" y="2" width="164" height="120" rx="9"/><path class="kept-free of-the-flap" d="M6 7 84 76 162 7"/>${is.includes("pen")
  ? `<circle cx="84" cy="74" r="25" fill="var(--open)" stroke="var(--on-open)" stroke-width="2.500"/><svg x="68" y="58" width="32" height="32">${draw("sign", "pen").text}</svg>` : ""}`, "envelope to-come")]);

/** The third way to read: a letter with its stamp, on a square of 64. */
export const WRITE = '<g transform="rotate(-6 32 32)"><rect x="4" y="13" width="56" height="39" rx="4" fill="var(--leaf)" stroke="var(--leaf-ink)" stroke-width="2.400"/><path d="M12 32h20M12 40h14" stroke="var(--leaf-ink)" stroke-width="2.400" stroke-linecap="round"/><rect x="40" y="18" width="14" height="17" rx="1.500" fill="var(--cover)"/><circle cx="47" cy="25" r="3.600" fill="var(--lamp)"/></g>';
export const wayToWrite = () => html([svg("0 0 64 64", WRITE, "way-sign")]);
