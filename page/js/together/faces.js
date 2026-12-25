// Eight of the twelve figures, drawn from one face: whoever came fifth to twelfth into a club. Fixed words and numbers only.

import { dots } from "../alone/parts.js";

export const INK = 'fill="none" stroke="var(--hair)" stroke-linecap="round" stroke-linejoin="round"';
const GREY = '#d9cfdc';
export const face = { // one face for all: neck, ears, brows, nose and cheeks; the mouth goes with the pose
  neck: (y = 0) => `<path d="M52 68h16v20c-3 8-13 8-16 0z" fill="var(--skin)"/><path d="M52 ${76 + y}c5 4 11 4 16 0v-4H52z" fill="var(--hair)" opacity=".18"/>`,
  oval: (ry = 23) => `<ellipse cx="60" cy="51" rx="19.500" ry="${ry}" fill="var(--skin)"/>`,
  ears: `<g fill="var(--skin)">${dots([[39.5, 54], [80.5, 54]], 5)}</g>`,
  brows: (ink = 'var(--hair)', wide = 1.8) => `<path d="M48 46.500q4-3 8-1M64 45.500q4-2 8 1" fill="none" stroke="${ink}" stroke-linecap="round" stroke-width="${wide}"/>`,
  nose: `<path d="M60 55l-2 7h3" ${INK} stroke-width="1.600" opacity=".7"/>`,
  cheeks: `<g fill="#E0456B" opacity=".36">${dots([[47, 62], [73, 62]], 4)}</g>`,
};
const smile = (is, y = 67) => is.includes('speaks') ? talks(60, y) : `<path d="M54 ${y}q6 5 12 0" ${INK} stroke-width="2"/>`;
export const talks = (x, y) => `<path d="M${x - 7} ${y - 2}q7 2.500 14 0c0 6-3 9-7 9s-7-3-7-9z" fill="var(--hair)"/><path d="M${x - 4} ${y + 4.5}q4-3 8 0-4 4-8 0z" fill="#E0456B"/>`;
export const coat = (cloth) => `<path d="M14 130C13 104 30 94 49 90c6 6 16 6 22 0 22 4 37 14 36 40v8H14z" fill="${cloth}"/>`;
export const wave = (sleeve) => `<g class="waves"><path d="M97 116 105 92" stroke="${sleeve}" stroke-width="19" stroke-linecap="round"/><path d="M106 86 106 70" stroke="var(--skin)" stroke-width="11" stroke-linecap="round"/><circle cx="106" cy="60" r="8.500" fill="var(--skin)"/>
  <path d="M100 56l-4-8M104 52l-1-10M109.500 52l3-9M113 57l5-6" stroke="var(--skin)" stroke-width="5" stroke-linecap="round"/></g>`;

// by the number of whoever wears it: skin, the clothes over the coat, the hair behind the face, and the face with the hair before it, by its poses
export const EIGHT = {
  // a cloud of curls, a gold chain
  4: ['#8f5634', `<path d="M49 90 60 108 71 90z" fill="var(--skin)"/><path d="M51 92q9 13 18 0" fill="none" stroke="#FFC94D" stroke-width="2"/>`,
    `<g fill="var(--hair)">${dots([[34, 46, 13], [33, 62, 12], [40, 29, 14], [59, 19, 15], [79, 28, 14], [86, 45, 13], [87, 61, 12], [39, 76, 11], [81, 76, 11]])}<rect x="38" y="24" width="44" height="52"/></g>`,
    (is) => `${face.oval()}<g fill="var(--hair)">${dots([[45, 36, 7], [54, 31, 7.5], [65, 31, 7.5], [75, 36, 7]])}</g>${face.brows()}${face.nose}${face.cheeks}${smile(is)}`],
  // an older man: bald above, white at the sides, a white moustache; a cardigan over a shirt
  5: ['#b9774a', `<path d="M49 89 60 114 71 89z" fill="#FFF8EC"/><path d="M49 89 60 116 71 89M60 116v22" fill="none" stroke="#FFF8EC" stroke-width="3" stroke-linejoin="round"/><g fill="#FFC94D">${dots([[66, 122], [66, 132]], 2.4)}</g>`,
    `<g fill="#E3D6E6">${dots([[40, 44, 6.5], [38.5, 53, 7], [41, 62, 6], [80, 44, 6.5], [81.5, 53, 7], [79, 62, 6]])}</g>`,
    (is) => `${face.ears}<path d="M40 42c0-16 9-25 20-25s20 9 20 25v13c0 13-9 21-20 21s-20-8-20-21z" fill="var(--skin)"/><path d="M52 27q8-3 16 0M53 32q7-2.500 14 0" ${INK} stroke-width="1.200" opacity=".3"/>
      ${face.brows('#F4ECF2', 3)}${face.nose}${face.cheeks}${is.includes('speaks') ? talks(60, 70) : ''}<path d="M46 67.500c4-6 10-6.500 14-3 4-3.500 10-3 14 3-5 3-10 2-14-.5-4 2.500-9 3.500-14 .5z" fill="#F4ECF2"/>`],
  // the hair up in a knot, large rings in the ears, a striped shirt
  6: ['#d39b6d', `<g stroke="#FFF8EC" stroke-width="4" stroke-linecap="round"><path d="M34 101h52M22 112h76M17 123h86M17 134h86"/></g><path d="M49 90c6 6 16 6 22 0l-3-4H52z" fill="var(--skin)"/>`,
    `<circle cx="60" cy="9" r="12" fill="var(--hair)"/><path d="M38 54C34 26 46 14 60 14s26 12 22 40c-1 6-3 9-5 10H43c-2-1-4-4-5-10z" fill="var(--hair)"/>`,
    (is) => `${face.oval()}<path d="M40 47c-1-18 8-28 20-28s21 10 20 28c-5-9-11-14-20-14s-15 5-20 14z" fill="var(--hair)"/><path d="M52 17q8 4 16 0" fill="none" stroke="#FFC94D" stroke-width="3.500" stroke-linecap="round"/>
      ${face.brows()}${face.nose}${face.cheeks}${smile(is)}<g fill="none" stroke="#FFC94D" stroke-width="2.600"><circle cx="39" cy="69" r="6"/><circle cx="81" cy="69" r="6"/></g>`],
  // young, the hair high to one side; a hood and its two cords
  7: ['#a5673d', `<path d="M34 100c0-14 10-18 26-18s26 4 26 18c-8 6-16 8-26 8s-18-2-26-8z" fill="var(--figure-7-low)"/><path d="M48 91c4 9 20 9 24 0l-3-6H51z" fill="var(--skin)"/><path d="M51 103v17M69 103v14" stroke="#FFF8EC" stroke-width="3" stroke-linecap="round"/>`,
    '',
    (is) => `${face.ears}<path d="M41 40c0-14 8-20 19-20s19 6 19 20v14c0 13-8 21-19 21s-19-8-19-21z" fill="var(--skin)"/><path d="M39 47C33 26 41 12 56 6c14-6 30 0 27 12 4 6 2 18-1 29-2-5-3-9-4-14-9 1-22-1-29-7-5 5-9 12-10 21z" fill="var(--hair)"/>
      ${face.brows('var(--hair)', 2.6)}${face.nose}${smile(is, 66)}`],
  // an older woman: grey, parted in the middle, a knot low at the neck, thin glasses, a shawl
  8: ['#a5673d', `<path d="M36 94c9 12 11 28 9 44H14v-8c-1-20 8-31 22-36zM84 94c-9 12-11 28-9 44h32v-8c1-20-9-31-23-36z" fill="#F6E1B8"/><path d="M36 94c9 12 11 28 9 44M84 94c-9 12-11 28-9 44" fill="none" stroke="#E08E12" stroke-width="3" stroke-dasharray="1 6" stroke-linecap="round"/>`,
    `<circle cx="86" cy="73" r="10" fill="${GREY}"/><path d="M37 54C34 25 47 14 60 14s26 11 23 40c-1 9-3 15-6 17H43c-3-2-5-8-6-17z" fill="${GREY}"/>`,
    (is) => `${face.oval()}<path d="M39 52c-1-19 7-31 21-32 14 1 22 13 21 32-4-10-12-18-21-29-9 11-17 19-21 29z" fill="${GREY}"/><path d="M60 15v8" stroke="#A998AE" stroke-width="1.500"/>
      ${face.brows('#A998AE', 2)}${face.nose}${face.cheeks}${smile(is)}<g fill="none" stroke="var(--hair)" stroke-width="1.600"><circle cx="52" cy="54" r="7.500"/><circle cx="68" cy="54" r="7.500"/></g>`],
  // hair to the shoulders, a small beard, a shirt with a standing collar
  9: ['#c68a5c', `<path d="M48 88c6 8 18 8 24 0l2 6c-8 8-20 8-28 0z" fill="#FFF8EC"/><path d="M60 99v26" stroke="#FFF8EC" stroke-width="5"/><g fill="var(--hair)">${dots([[60, 106], [60, 115]], 1.7)}</g>`,
    `<path d="M37 48C34 22 48 11 60 11s26 11 23 37c0 16 3 28 8 38-8 6-17 5-22 0H51c-5 5-14 6-22 0 5-10 8-22 8-38z" fill="var(--hair)"/>`,
    (is) => `${face.oval(24)}<path d="M49 64c1 11 5 15 11 15s10-4 11-15c-3 2-6 2-11 .5-5 1.500-8 1.500-11-.5z" fill="var(--hair)"/><path d="M39 50c-2-19 7-31 21-31s23 12 21 31c-8-4-17-13-21-26-4 13-13 22-21 26z" fill="var(--hair)"/>
      ${face.brows('var(--hair)', 2.4)}${face.nose}${is.includes('speaks') ? '<path d="M54 68q6 2 12 0c0 5-2 7-6 7s-6-2-6-7z" fill="#FFF8EC"/>' : '<path d="M54.500 69q5.500 4 11 0" fill="none" stroke="#FFF8EC" stroke-width="2.200" stroke-linecap="round"/>'}`],
  // cut short, a straight fringe, dungarees
  10: ['#7a4428', `<path d="M38 94h9l2 16h22l2-16h9l2 44H36z" fill="#3646A6"/><g fill="#FFC94D">${dots([[48, 111], [72, 111]], 3)}</g>`,
    `<path d="M37 50C33 24 46 11 60 11s27 13 23 39c-1 9-3 14-5 18l-6-4H48l-6 4c-2-4-4-9-5-18z" fill="var(--hair)"/>`,
    (is) => `${face.oval()}<path d="M38 47C36 26 47 15 60 15s24 11 22 32c-3-3-4-5-5-7-11 3-23 3-34 0-1 2-2 4-5 7z" fill="var(--hair)"/>${face.nose}${face.cheeks}${smile(is)}<g fill="#FFC94D">${dots([[40, 64], [80, 64]], 2.8)}</g>`],
  // a side parting, square glasses, a dark moustache; a jacket
  11: ['#8f5634', `<path d="M49 89 60 118 71 89z" fill="#FFF8EC"/><path d="M48 88 60 120 72 88l9 6-21 44-21-44z" fill="var(--figure-11-low)"/><path d="M52 90 60 110 68 90z" fill="#FFF8EC"/>`,
    `<path d="M39 48C35 26 46 13 60 13s25 13 21 35z" fill="var(--hair)"/>`,
    (is) => `${face.ears}<path d="M41 42c0-14 8-20 19-20s19 6 19 20v13c0 13-8 20-19 20s-19-7-19-20z" fill="var(--skin)"/><path d="M39 45c-1-17 7-28 22-28 14 0 21 9 20 28-2-7-5-11-8-13-10 1-19-1-25-5-3 5-7 10-9 18z" fill="var(--hair)"/>
      ${face.nose}<g fill="none" stroke="#FFF8EC" stroke-width="2.400"><rect x="43.500" y="47" width="14" height="12" rx="3"/><rect x="62.500" y="47" width="14" height="12" rx="3"/><path d="M57.500 52h5"/></g>
      ${is.includes('speaks') ? talks(60, 69) : ''}<path d="M49 68c2-5.500 7-6.500 11-3.500 4-3 9-2 11 3.500-4 2.500-8 1.500-11-1-3 2.500-7 3.500-11 1z" fill="var(--hair)"/>`],
};
