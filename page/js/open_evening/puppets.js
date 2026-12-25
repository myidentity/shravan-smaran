// The three of the open evening: string puppets of wood, jaws and joints to be seen. The app plays them, so they are never drawn as a person is
// (`../together/figures.js`). Made from numbers and fixed words only, like `../alone/parts.js`.

import { dots, svg } from "../alone/parts.js";
import { html } from "../html.js";

const PUPPETS = {
  leela: { cloth: '#CC2B56', trim: '#FFC94D', skirt: 'M46 104h28l18 62q-32 9-64 0z',
    on: `<path d="M36 74C31 46 44 38 60 38s29 8 24 36c-4-8-6-17-7-22-10 3-24 3-34 0-1 5-3 14-7 22z" fill="var(--hair)"/><circle cx="60" cy="34" r="9" fill="var(--hair)"/><g fill="#FFF8EC">${dots([[52, 38], [60, 41], [68, 38]], 3.4)}</g>` },
  arun: { cloth: '#17777C', trim: '#FFF8EC', skirt: 'M44 104h32l8 58q-24 7-48 0z',
    more: '<path d="M60 76c-4-3.500-10-3-13 .5 4 2.500 10 2.500 13 0 3 2.500 9 2.500 13 0-3-3.500-9-4-13-.5z" fill="var(--hair)"/>',
    on: `<path d="M35 57c-3-19 10-27 25-27s28 8 25 27c-14-7-36-7-50 0z" fill="#FF7F94"/><path d="M37 50c14-9 32-10 45-3M40 41c11-8 25-9 37-4" fill="none" stroke="#CC2B56" stroke-width="2.600"/><circle cx="60" cy="47" r="4.500" fill="#FFC94D"/>` },
  dev: { cloth: '#4457C4', trim: '#FFC94D', skirt: 'M44 104h32l8 58q-24 7-48 0z',
    on: '<path d="M36 58C38 38 52 24 66 20c2 12 14 22 18 38-14-7-34-7-48 0z" fill="#A98AE0"/><path d="M36 58c14-7 34-7 48 0" fill="none" stroke="#CC2B56" stroke-width="5" stroke-linecap="round"/><circle cx="66" cy="19" r="5" fill="#CC2B56"/>' },
};
/** `number`: 1, 2 or 3, as `played` in `server/MESSAGES.md`. */
const one = (number) => Object.values(PUPPETS)[number - 1];

const WOOD = 'stroke="var(--wood-low)" stroke-linecap="round" fill="none"';

/** The head. "speaks": the jaw has dropped between its two slits; "rests": wooden lids over the eyes; "up": it looks at what hangs above it. */
function head({ more = '', on }, is) {
  const speaks = is.includes('speaks'), rests = is.includes('rests'), look = is.includes('up') ? [0, -2.2] : [1, 1];
  const eyes = rests ? `<g fill="var(--wood)" stroke="var(--wood-low)" stroke-width="1.800"><circle cx="51" cy="64" r="5"/><circle cx="69" cy="64" r="5"/></g><path d="M46.200 65.500q4.800 3 9.600 0M64.200 65.500q4.800 3 9.600 0" ${WOOD} stroke-width="2"/>`
    : `<g fill="#FFF8EC" stroke="var(--hair)" stroke-width="1.800"><circle cx="51" cy="64" r="5"/><circle cx="69" cy="64" r="5"/></g><g fill="var(--hair)">${dots([[51 + look[0], 64 + look[1]], [69 + look[0], 64 + look[1]]], 2.2)}</g>`;
  const jaw = speaks
    ? `<path d="M52 77.500h16V90H52z" fill="var(--hair)"/><path d="M52 88h16v9.500q-8 4.500-16 0z" fill="var(--wood)" stroke="var(--wood-low)" stroke-width="1.800" stroke-linejoin="round"/><path d="M52 88q8 3.500 16 0v2.500q-8 5-16 0z" fill="#CC2B56"/><path d="M52 79q8 3 16 0v-2H52z" fill="#CC2B56"/>`
    : `<path d="M52 79v13M68 79v13" ${WOOD} stroke-width="2"/>${rests ? `<path d="M53 81.500h14" stroke="#CC2B56" stroke-width="3" stroke-linecap="round"/>` : '<path d="M52 79q8 5 16 0-3 7-8 7t-8-7z" fill="#CC2B56"/>'}`;
  return `<ellipse class="carved" cx="60" cy="68" rx="24" ry="26" fill="var(--wood)"/><path d="M42 62c-2 6-2 12 0 17M78 62c2 6 2 12 0 17" ${WOOD} stroke-width="1.800"/>${eyes}
    <path d="M60 66v6" ${WOOD} stroke-width="3"/><g fill="#E0456B" opacity=".75">${dots([[45, 74], [75, 74]], 4)}</g>${jaw}${more}${on}`;
}
const bar = '<rect class="bar" x="12" y="6" width="96" height="9" rx="4.500"/><rect class="bar" x="55" y="0" width="10" height="21" rx="4"/>';
const limb = (a, b, c, colour) => `<path d="M${a}L${b}" stroke="${colour}" stroke-width="9" stroke-linecap="round" fill="none"/><path d="M${b}L${c}" ${WOOD} stroke-width="9"/><path d="M${b}L${c}" stroke="var(--wood)" stroke-width="5.500" stroke-linecap="round" fill="none"/>`;

/** The whole doll, hanging: only where nothing hides its feet (4-01). */
export const puppet = (number, ...is) => {
  const p = one(number);
  return html([svg('0 0 120 206', `<g class="strings"><path d="M60-400V10M22 12 17 142M60 12v24M98 12l5 130"/></g>${bar}
    <path d="M50 160v14M70 160v14" ${WOOD} stroke-width="7"/><path d="M50 177v13h-6M70 177v13h6" ${WOOD} stroke-width="9.500" stroke-linejoin="round"/><path d="M50 177v13h-6M70 177v13h6" stroke="var(--wood)" stroke-width="6" stroke-linecap="round" stroke-linejoin="round" fill="none"/><g class="joints">${dots([[50, 175], [70, 175]], 3)}</g>
    <path d="${p.skirt}" fill="${p.cloth}" stroke="${p.cloth}" stroke-width="8" stroke-linejoin="round"/><path d="M44 153q16 5 32 0" fill="none" stroke="${p.trim}" stroke-width="3" stroke-dasharray="1 6" stroke-linecap="round"/><path d="M60 106v40" stroke="${p.trim}" stroke-width="2.500" stroke-dasharray="5 5"/>
    ${limb('42 108', '26 122', '17 142', p.cloth)}${limb('78 108', '94 122', '103 142', p.cloth)}<g class="joints">${dots([[26, 122], [94, 122]], 3)}</g><g class="carved" fill="var(--wood)">${dots([[17, 144], [103, 144]], 6)}</g>
    <rect x="55" y="90" width="10" height="13" fill="var(--wood-low)"/>${head(p, is)}`, 'puppet')]);
};

/** The same doll on the wall beside her, on the square of a person (`.bench .person`): its strings go up into the tree, its two wooden hands lie on the
 * wall. "rests": the head has sunk, the strings of the arms are slack. */
export const seated = (number, ...is) => {
  const p = one(number), rests = is.includes('rests');
  const arms = rests ? 'M22 0C14 60 40 90 27 128M98 0c8 60-18 90-5 128' : 'M22 0 27 128M98 0 93 128';
  return html([svg('0 0 120 138', `<g class="strings"><path d="M60-900V0M60 0v24${arms}"/></g><g transform="translate(0 -12)">${bar}</g>
    <path d="M22 138c-1-20 8-32 24-35h28c16 3 25 15 24 35z" fill="${p.cloth}"/><path d="M60 104v34" stroke="${p.trim}" stroke-width="2.500" stroke-dasharray="5 5"/>
    <g class="joints">${dots([[34, 113], [86, 113]], 2.6)}</g>
    <rect x="55" y="${rests ? 88 : 84}" width="10" height="${rests ? 16 : 20}" fill="var(--wood-low)"/><g class="head"><g transform="translate(0 ${rests ? -2 : -8})">${head(p, is)}</g></g>
    <g class="carved" fill="var(--wood)"><rect x="17" y="123" width="20" height="14" rx="6.500"/><rect x="83" y="123" width="20" height="14" rx="6.500"/></g><path d="M24 129v6M30 129v6M90 129v6M96 129v6" ${WOOD} stroke-width="1.600"/>`, `person of-wood ${rests ? 'rests' : ''}`)]);
};

/** Only its head on two short strings, for a round window: the row of who listens (`.face`), and whose words Svaram answers. */
export const headAlone = (number, ...is) => html([svg('0 0 120 138', `<g class="strings"><path d="M44-30v60M76-30v60"/></g><rect x="51" y="82" width="18" height="16" fill="var(--wood-low)"/><path d="M18 138c0-26 12-40 28-43h28c16 3 28 17 28 43z" fill="${one(number).cloth}"/>
    <g transform="translate(-1.500 -17)">${head(one(number), is)}</g>`, 'person of-wood')]);
