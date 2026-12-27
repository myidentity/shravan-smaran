// The pictures of the cards. Whoever makes a card gives ONE word for its idea (`book/cards.py`, DRAWINGS):
//   lamp   right and wrong, knowing, learning, praying        hands  giving, helping, sharing, work
//   home   mother, family, love, missing somebody             path   daring, beginning, going on, choosing
//   bird   a word or a name one asked about, something said   rain   illness, loss, fear, having little
//   book   anything else, and any word that is not one of these
// Each has two sides: the question, and the answer, on which its light is on. Made from numbers and fixed words only, like `../alone/parts.js`.

import { coverart, dots, svg } from "../alone/parts.js";
import { html } from "../html.js";
import { another, art } from "../shelf/covers.js";

const GROUND = '<path d="M-1600 230C-700 214-240 190 171 190S1040 214 1940 230V420H-1600z" fill="var(--ground)"/>';
const glow = (y, r = 98) => `<circle class="glow" cx="171" cy="${y}" r="${r}"/>`;
const flame = (x, y, s = 1) => `<g transform="translate(${x} ${y}) scale(${s})"><g class="flame"><path d="M0 0C-15-5-13-20 0-38 13-20 15-5 0 0z" fill="#F2A51F"/><path d="M0-2C-7-5-6-13 0-22 6-13 7-5 0-2z" fill="#FFF8EC"/></g></g>`;
const DRAWN = {
  lamp: (lit) => `${lit ? glow(104, 112) : ''}${GROUND}
    <g fill="#FFC94D"><path d="M117 224c5-25 28-31 54-31s49 6 54 31z"/><rect x="162" y="52" width="18" height="150"/></g><path d="M173 60h7v140h-7z" fill="#E08E12"/>
    <g fill="#FFC94D"><rect x="151" y="154" width="40" height="11" rx="5.500"/><rect x="151" y="180" width="40" height="11" rx="5.500"/><rect x="154" y="80" width="34" height="10" rx="5"/><circle cx="171" cy="50" r="15"/><circle cx="171" cy="31" r="7"/>
    <path d="M97 104h148c-5 26-32 40-74 40s-69-14-74-40z"/></g><g fill="#E08E12"><path d="M97 104h148c-1 4-2 7-4 10H101c-2-3-3-6-4-10z"/><path d="M121 214h100l4 10H117z"/></g>
    <g stroke="#FFF8EC" stroke-width="5" stroke-linecap="round">${[110, 232].map((x) => `<path d="M${x} 103v-7"/>`).join('')}</g>${lit ? flame(110, 98, 1.45) + flame(232, 98, 1.45) : ''}`,
  hands: (lit) => `${lit ? glow(112, 92) : ''}
    <path d="M-300 214C-80 226 20 214 78 178l22 34C30 256-90 262-300 262z" fill="#17777C"/><path d="M78 178l22 34" stroke="#FFC94D" stroke-width="9" stroke-linecap="round"/>
    <path d="M88 184c16-14 34-22 56-22h34c9 0 9 13 0 14l-24 2c20 4 40-2 58-12 9-5 17 6 9 13-26 22-52 34-88 32-14 0-22 2-32 6z" fill="#B9774A"/>
    <path d="M642 188C460 176 330 146 ${lit ? '270 118' : '290 92'}l-14 26c50 40 180 74 386 86z" fill="#FFF8EC"/>
    <path d="${lit ? 'M272 116c-14-8-32-14-50-12l-20 4c-8 2-6 13 2 12l20-2c-8 6-18 9-27 10-8 1-7 13 1 13 22 0 42-2 60 2z' : 'M292 90c-14-8-32-14-50-12l-20 4c-8 2-6 13 2 12l20-2c-8 6-18 9-27 10-8 1-7 13 1 13 22 0 42-2 60 2z'}" fill="#A5673D"/>
    <g transform="translate(${lit ? 172 : 150} ${lit ? 132 : 138})"><circle r="24" fill="#FFC94D"/><g fill="#E08E12">${dots([[-10, -6], [4, -13], [10, 4], [-3, 8], [-14, 8]], 2.6)}</g></g>`,
  home: (lit) => `${lit ? glow(140, 104) : '<circle cx="250" cy="76" r="26" fill="#FFF8EC"/>'}${GROUND}
    <path d="M97 124h148v92H97z" fill="#45184F"/><path d="M75 130 171 56l96 74z" fill="${lit ? '#CC2B56' : '#6C2F7C'}"/><path d="M75 130h192" stroke="#2B1033" stroke-width="6" stroke-linecap="round"/>
    <path d="M149 216v-50a22 22 0 0 1 44 0v50z" fill="${lit ? '#FFC94D' : '#2B1033'}"/><g fill="${lit ? '#FFC94D' : '#2B1033'}"><rect x="111" y="146" width="24" height="26" rx="3"/><rect x="207" y="146" width="24" height="26" rx="3"/></g>
    ${lit ? '<path d="M152 216c-2-24 2-38 11-40 10 2 14 16 12 40z" fill="#17777C"/><circle cx="163" cy="168" r="7" fill="#2B1033"/><path d="M176 216c0-14 2-19 7-20 5 1 8 7 7 20z" fill="#FFF8EC"/><circle cx="183" cy="190" r="5.500" fill="#2B1033"/>' : ''}`,
  path: (lit) => `<circle cx="171" cy="${lit ? 96 : 148}" r="${lit ? 78 : 58}" fill="var(--sun)"/><path d="M-1600 170C-700 120 60 162 171 150 280 134 900 120 1940 170V420H-1600z" fill="var(--ground)"/>
    <path d="M163 151c-46 22 70 26 22 44-40 16-100 16-116 70h176c14-32-6-44 6-64 14-24 2-40-70-50z" fill="#F4DCAE"/>
    <g fill="#45184F">${[[148, 232, 1, 8], [180, 212, 0.8, 14], [208, 198, 0.62, 10], ...(lit ? [[196, 184, 0.5, -30], [182, 174, 0.4, -40], [172, 164, 0.32, -8]] : [])].map(([x, y, s, turn]) => `<g transform="translate(${x} ${y}) rotate(${turn}) scale(${s})"><path d="M-7 9C-8 0-7-6 0-7S8 0 6 8C4 14-6 15-7 9z"/>${dots([[-6, -13, 3.2], [0, -15, 2.7], [5, -13, 2.3], [9, -9, 2]])}</g>`).join('')}</g>`,
  bird: (lit) => `${lit ? glow(112, 96) : ''}<path d="M-300 176C-60 200 200 192 420 150L700 120v20C520 170 240 236-300 200z" fill="var(--bark)"/>
    <g fill="var(--tree)">${[[52, 176, -30], [78, 206, 30], [272, 164, -36], [306, 184, 24], [334, 146, -20]].map(([x, y, turn]) => `<path d="M-24 0q24-27 48 0q-24 27-48 0z" transform="translate(${x} ${y}) rotate(${turn})"/>`).join('')}</g>
    <path d="M160 196v-18M180 194v-18" stroke="#E08E12" stroke-width="5" stroke-linecap="round"/><path d="M112 134 68 176l58-14z" fill="#8E1B3C"/>
    <path d="M108 146c0-42 30-74 66-74 24 0 40 16 40 38 0 46-28 76-60 76-28 0-46-16-46-40z" fill="#CC2B56"/><path d="M122 142c10-14 34-16 46 0-4 22-36 30-52 18z" fill="#8E1B3C"/>
    <path d="M196 144c4 24-18 42-42 42 22-6 34-20 42-42z" fill="#FF7F94"/>
    ${lit ? '<path d="M210 92l28-12-22 20zM210 102l26 10-28 4z" fill="#FFC94D"/><circle cx="190" cy="98" r="5" fill="#FFF8EC"/><circle cx="191" cy="98" r="2.500" fill="#2B1033"/>' : '<path d="M212 98l24 9-24 9z" fill="#FFC94D"/><path d="M184 98q6 5 12 0" fill="none" stroke="#2B1033" stroke-width="3" stroke-linecap="round"/>'}
    ${lit ? `<g stroke="var(--lamp-ring)" stroke-width="1.600" fill="var(--lamp)">${dots([[258, 62, 7], [282, 84, 5.5], [272, 38, 4.5]])}</g>` : ''}`,
  rain: (lit) => `${lit ? '<circle cx="226" cy="76" r="52" fill="var(--sun)"/>' : ''}${GROUND}
    <g fill="#FFF8EC" ${lit ? 'transform="translate(-46 -8)"' : ''}>${dots([[128, 84, 30], [166, 62, 38], [208, 82, 32]])}<rect x="100" y="78" width="138" height="36" rx="18"/></g>
    <g stroke="#45184F" stroke-width="5" stroke-linecap="round">${(lit ? [[88, 124], [112, 134]] : [[116, 128], [142, 142], [168, 126], [196, 144], [222, 128]]).map(([x, y]) => `<path d="M${x} ${y}l-5 15"/>`).join('')}</g>
    <path d="M171 212c0-20 0-${lit ? '34 0-46' : '20 0-28'}" fill="none" stroke="#45184F" stroke-width="6" stroke-linecap="round"/><path d="M171 200c-6-18-24-20-34-16 4 14 18 22 34 16zM171 194c6-18 24-20 34-16-4 14-18 22-34 16z" fill="#45184F"/>
    ${lit ? `<g transform="translate(171 156)"><g fill="#CC2B56">${dots([[0, -14], [13, -4], [8, 11], [-8, 11], [-13, -4]], 10)}</g><circle r="8" fill="#FFC94D"/></g>` : ''}`,
  book: (lit, book) => `${lit ? glow(120, 100) : ''}${GROUND}${lit
    ? `<path d="M171 92C140 76 104 74 66 80v118c38-6 74-4 105 12 31-16 67-18 105-12V80c-38-6-74-4-105 12z" fill="var(--cover)"/><path d="M171 90C144 74 112 72 76 76v110c36-4 68-2 95 14 27-16 59-18 95-14V76c-36-4-68-2-95 14z" fill="#FFF8EC"/>
       <path d="M171 90v110" stroke="#DCC59C" stroke-width="3"/><g stroke="#A98BB2" stroke-width="4" stroke-linecap="round">${[100, 118, 136, 154].map((y) => `<path d="M94 ${y}c18 0 36 2 58 9M190 ${y + 9}c22-7 40-9 58-9"/>`).join('')}</g><path d="M224 72h16v52l-8-8-8 8z" fill="#FFC94D"/>`
    : `<g transform="translate(118 62) rotate(-4 50 70)"><rect x="2" y="2" width="112" height="142" rx="4" fill="#DCC59C"/><svg width="106" height="142" viewBox="0 0 84 112"><rect width="84" height="112" rx="4" fill="var(--cover)"/>${another(book) ? art(book) : coverart()}<rect width="6" height="112" fill="#2B1033" opacity=".2"/></svg></g>`}`,
};

export const WORDS = Object.keys(DRAWN);

/** The picture on one side of a card. `lit`: the side of the answer; `book`: whose card it is, for its cover. */
export function scene(word, lit = false, book = null) {
  const known = WORDS.includes(word) ? word : "book";
  return html`<div class="scene of-${known}" data-key="scene">${html([svg("41 0 260 240", DRAWN[known](lit, book), "drawing", 'preserveAspectRatio="xMidYMax meet"')])}</div>`;
}
