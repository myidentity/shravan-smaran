// The figures of a club, and the voice between the roots that hold what Svaram says. A figure goes with the order in which people came
// into the club, never with a name, and is the same on every phone. Made from numbers and fixed words only, like `../alone/parts.js`.

import { coverart, dots, hand, hang, reader, svg } from "../alone/parts.js";
import { html } from "../html.js";
import { coat, EIGHT, face, INK, talks, wave } from "./faces.js";

// ---- the friends, in the reader's hand. Eyes: "closed", "up"; "phones"; "back": in the second row, behind the wall, no hands; "waves"
const friend = (skin, cloth, is, [left, right], body, head, over = '') => svg(is.includes('back') ? '0 0 120 160' : '0 0 120 138',
  `${is.includes('back') ? `<rect x="14" y="128" width="94" height="32" fill="${cloth}"/>` : ''}${body}<g class="head">${head}</g>${over}${['back', 'nohands'].some((pose) => is.includes(pose)) ? '' : hand(left) + (is.includes('waves') ? '' : hand(right))}`,
  'person', `style="--skin:${skin}"`);
const eyes = (x1, x2, y, is) => is.includes('closed') ? `<path d="M${x1 - 4} ${y}q4 3.500 8 0M${x2 - 4} ${y}q4 3.500 8 0" ${INK} stroke-width="2.200"/>`
  : `<g fill="var(--hair)">${dots(is.includes('up') ? [[x1 + 0.5, y - 2.5], [x2 + 0.5, y - 2.5]] : [[x1, y], [x2, y]], 2.3)}</g>`;
const phones = (l, r, y) => `<path d="M${l + 6} ${y}C${l + 2} ${y - 49} ${r - 2} ${y - 49} ${r - 6} ${y}" fill="none" stroke="var(--cover)" stroke-width="5" stroke-linecap="round"/>
  <rect x="${l}" y="${y - 4}" width="11" height="22" rx="5.500" fill="var(--cover)"/><rect x="${r - 11}" y="${y - 4}" width="11" height="22" rx="5.500" fill="var(--cover)"/>`;

const plait = (...is) => friend('#8f5634', 'var(--friend-1)', is, [38, 74],
  `<path d="M14 130C13 106 28 95 49 90c6 6 16 6 22 0 22 5 37 16 36 40v8H14z" fill="var(--friend-1)"/><path d="M44 92c14 10 34 20 60 24 3 4 4 9 4 22H66C54 122 46 106 44 92z" fill="#FFC94D"/>
   <path d="M44 92c14 10 34 20 60 24" fill="none" stroke="#FFF8EC" stroke-width="2.500" stroke-dasharray="1 6" stroke-linecap="round"/>`,
  `<path d="M52 68h16v20c-3 8-13 8-16 0z" fill="var(--skin)"/><path d="M52 76c5 4 11 4 16 0v-4H52z" fill="var(--hair)" opacity=".2"/>
   <path d="M36 52C34 24 48 13 60 13s26 11 24 39c-1 8-3 14-6 17H42c-3-3-5-9-6-17z" fill="var(--hair)"/><ellipse cx="60" cy="51" rx="19" ry="23" fill="var(--skin)"/>
   <path d="M40 48c1-17 9-26 20-27 11 1 19 10 20 27-7-5-16-12-20-22-4 10-13 17-20 22z" fill="var(--hair)"/><circle cx="60" cy="42" r="2.500" fill="#E0456B"/>
   ${eyes(52, 68, 54, is)}<path d="M48 47q4-3 8-1M64 46q4-2 8 1" ${INK} stroke-width="1.800"/><path d="M61 55l2 7h3" ${INK} stroke-width="1.600" opacity=".7"/>
   <path d="M54 66q6 5 12 0" ${INK} stroke-width="2"/><g fill="#E0456B" opacity=".38">${dots([[47, 62], [73, 62]], 4)}</g>${is.includes('phones') ? phones(30, 90, 50) : ''}`,
  `<path d="M40 60c-12 8-14 24-10 38 2 8 0 14-3 18" fill="none" stroke="var(--hair)" stroke-width="10" stroke-linecap="round"/><g fill="#FFF8EC">${dots(is.includes('phones') ? [[29, 78], [24, 84], [31, 86]] : [[34, 64], [29, 70], [36, 71]], 3.6)}</g>`);

const glasses = (...is) => friend('#a5673d', 'var(--friend-2)', is, [22, 74],
  `<path d="M10 130C9 104 27 94 48 89c7 7 17 7 24 0 22 5 39 15 38 41v8H10z" fill="var(--friend-2)"/><path d="M48 88l12 16 12-16 7 5-12 20-7-7-7 7-12-20z" fill="#FFF8EC"/><path d="M60 108v30" stroke="#FFF8EC" stroke-width="2"/>`,
  `<path d="M51 68h18v18c-4 9-14 9-18 0z" fill="var(--skin)"/><path d="M39 46C36 26 46 12 62 12c16 0 24 11 21 34z" fill="var(--hair)"/><g fill="var(--skin)">${dots([[39.5, 54], [81, 54]], 5)}</g>
   <path d="M40 44c0-14 9-20 20-20s21 6 21 20v12c0 14-10 22-21 22s-20-8-20-22z" fill="var(--skin)"/><path d="M40 56c3 6 6 7 10 6 4-2 16-2 21 0 4 1 7 0 10-6 1 18-9 25-21 25s-21-7-20-25z" fill="var(--hair)"/>
   <path d="M52 67q8.500 6 17 0" fill="none" stroke="#FFF8EC" stroke-width="3" stroke-linecap="round"/><path d="M38 42c2-14 10-22 24-22 13 0 20 8 21 21-6 0-14-3-18-9-6 7-17 11-27 10z" fill="var(--hair)"/>
   ${eyes(52, 69, 52, is)}<g fill="none" stroke="#FFC94D" stroke-width="2.400"><circle cx="52" cy="52" r="7"/><circle cx="69" cy="52" r="7"/><path d="M59 51h3"/></g>${is.includes('phones') ? phones(30, 91, 50) : ''}`);

const curls = (...is) => friend('#c68a5c', 'var(--friend-3)', is, [24, 72],
  `<path d="M14 130C13 104 30 94 50 90c6 6 16 6 22 0 22 4 37 14 36 40v8H14z" fill="var(--friend-3)"/><path d="M50 90c5 9 17 9 22 0" fill="none" stroke="#FFF8EC" stroke-width="3.500" stroke-linecap="round"/>
   ${is.includes('waves') ? '<g class="waves"><path d="M97 116 105 92" stroke="#8f6fcb" stroke-width="19" stroke-linecap="round"/><path d="M106 86 106 70" stroke="var(--skin)" stroke-width="11" stroke-linecap="round"/><circle cx="106" cy="60" r="8.500" fill="var(--skin)"/><path d="M100 56l-4-8M104 52l-1-10M109.500 52l3-9M113 57l5-6" stroke="var(--skin)" stroke-width="5" stroke-linecap="round"/></g>' : ''}`,
  `<path d="M53 68h16v20c-3 8-13 8-16 0z" fill="var(--skin)"/><path d="M53 78c5 4 11 4 16 0v-4H53z" fill="var(--hair)" opacity=".18"/>
   <g fill="var(--hair)">${dots([[40, 36, 9], [46, 25, 10], [59, 19, 11], [73, 24, 10], [81, 35, 9], [40, 46, 6], [82, 46, 6]])}<rect x="42" y="24" width="38" height="24"/></g>
   <ellipse cx="61" cy="54" rx="20" ry="23" fill="var(--skin)"/><g fill="var(--hair)">${dots([[50, 34], [61, 32], [72, 34]], 7)}</g>
   ${eyes(53, 70, 56, is)}<path d="M49 49q4-3 8-1M66 48q4-2 8 1" ${INK} stroke-width="1.800"/><path d="M61 57l-2 7h3" ${INK} stroke-width="1.600" opacity=".7"/>
   <path d="${is.includes('waves') ? 'M53 68h16c-1 7-15 7-16 0z' : 'M55 68q6 4 12 0'}" ${is.includes('waves') ? 'fill="#FFF8EC" stroke="var(--hair)" stroke-linejoin="round"' : INK} stroke-width="2"/><g fill="#E0456B" opacity=".34">${dots([[48, 64], [75, 64]], 4)}</g>${is.includes('phones') ? phones(28, 94, 52) : ''}`);

// ---- the voice between the two roots that hold a board
const between = () => svg('0 0 200 60', `<g class="roots">${[42, 58, 48, 66, 56, 68, 46, 56].map((long, i) => hang(10.5 + i * 24, long, i)).join('')}</g>`, 'between');

// ---- the closed book, held to the chest by whoever's skin it is
const held = () => `<g transform="translate(36 78) rotate(-3 24 60)"><rect x="1" y="1.500" width="50" height="62" rx="2" fill="var(--leaf-edge)"/><svg width="48" height="64" viewBox="0 0 84 112"><rect width="84" height="112" rx="5" fill="var(--cover)"/>${coverart()}<rect width="6" height="112" fill="#2B1033" opacity=".2"/></svg></g>
  <g fill="var(--skin)">${[0, 1, 2, 3].map((i) => `<rect x="${i % 3 ? 28 : 30}" y="${101 + i * 6.5}" width="${i % 3 ? 17 : 14}" height="6" rx="3"/><rect x="${i % 3 ? 77 : 78}" y="${98 + i * 6.5}" width="${i % 3 ? 17 : 14}" height="6" rx="3"/>`).join('')}</g>`;
const over = (drawn, more) => drawn.replace(/<\/svg>$/, `${more}</svg>`);

/** One of the last eight, of the one face. */
const drawnHere = (n) => (...is) => {
  const [skin, clothes, behind, front] = EIGHT[n], cloth = `var(--figure-${n})`;
  return friend(skin, cloth, is, [24, 72], coat(cloth) + clothes + (is.includes('waves') ? wave(`var(--figure-${n}-low, ${cloth})`) : ''),
    `${behind}${face.neck()}${front(is)}${eyes(52, 68, 54, is)}${is.includes('phones') ? phones(29, 91, 50) : ''}`);
};

// what the first of the friends had no pose for yet: a mouth that speaks, an arm that waves
const open = (x, y, r = 9) => `<g class="head"><ellipse cx="${x}" cy="${y + 1}" rx="${r}" ry="4" fill="var(--skin)"/>${talks(x, y)}</g>`;
const beard = '<g class="head"><path d="M50 65h21v8H50z" fill="var(--hair)"/><path d="M53 66q7.500 2 15 0c0 6-3 8-7.500 8s-7.500-2-7.500-8z" fill="#FFF8EC"/></g>';
const also = (drawn, speaks, sleeve) => (...is) =>
  over(drawn(...is), (is.includes('speaks') ? speaks : '') + (sleeve && is.includes('waves') ? wave(sleeve) : ''));

const FIGURES = [reader, also(plait, open(60, 67), '#115e62'), also(glasses, beard, '#3646a6'), also(curls, open(61, 69)),
  ...[4, 5, 6, 7, 8, 9, 10, 11].map(drawnHere)];
export const MOST = FIGURES.length;

/** The figure of whoever came as number `colour` (0: who made the club). `how`: "closed" or "up" for the eyes, "phones", "back" for the second
 * row, "waves", "speaks", "holds" the closed book; a pose that nobody knows does nothing. */
export function figure(colour, ...how) {
  const drawn = FIGURES[colour % MOST];
  return html([how.includes('holds') ? over(drawn(...how, 'nohands'), held()) : drawn(...how)]);
}

/** The place that is kept on the wall for whoever opens the club's address: nobody's face yet. */
export const keptPlace = () => html([svg('0 0 120 138', '<path class="awaited" d="M14 130.5C13 105 30 95 49 90V80C38 74 34 62 34 48 34 24 46 12 60 12s26 12 26 36c0 14-4 26-15 32v10c19 5 36 15 35 40.5"/>', 'person')]);

/** Who made the club keeps that place: an arm lies along the wall, and the hand pats it now and then. */
export const keeper = () => html([over(reader('nohands'), `<g class="pats"><path d="M27 113C16 122 8 126-3 129" fill="none" stroke="var(--you-low)" stroke-width="19" stroke-linecap="round"/>
  <path d="M-6 130h-12" stroke="var(--skin)" stroke-width="12" stroke-linecap="round"/><path d="M-20 126.500h-10M-20 131h-12M-19 135.500h-10" stroke="var(--skin)" stroke-width="5" stroke-linecap="round"/></g>${hand(72)}`)]);

// all twelve on one wall, in three rows: [figure, x, row, tilt]
const CROWD = [[8, 40, 2, 3], [9, 134, 2, -3], [10, 228, 2, 4], [11, 320, 2, -4], [4, 86, 1, -4], [5, 180, 1, 4], [6, 270, 1, -4], [3, 352, 1, 4],
  [7, 38, 0, 5], [1, 140, 0, -4], [2, 242, 0, 3], [0, 340, 0, -4]];
const WIDE = 124;
/** A club that is full. */
export const crowd = () => html([svg('0 0 390 268', CROWD.map(([who, x, row, turn]) => FIGURES[who](...(row ? ['back'] : []))
  .replace(/^<svg class="person"/, `<svg x="${x - WIDE / 2}" y="${268 - WIDE * 1.15 - row * 52}" width="${WIDE}" height="${(WIDE * (row ? 160 : 138)) / 120}" overflow="visible"`)
  .replace('<g class="head"', `<g style="--tilt:${turn}deg" class="head"`)).join(''), 'crowd')]);

/** The voice between the two roots of a board. */
export const voiceBetween = () => html([between()]);
