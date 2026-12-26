// The drawings: the tree, whose hanging roots are the voice; the one who listens; the book. Each function gives the markup of one
// drawing, made here from numbers and fixed words only.

import { html } from "../html.js";

const root = document.documentElement;
const svg = (box, inside, cls = '', more = '') => `<svg class="${cls}" viewBox="${box}" aria-hidden="true" ${more}>${inside}</svg>`;
const dots = (list, r) => list.map(([x, y, own]) => `<circle cx="${x}" cy="${y}" r="${own || r}"/>`).join('');

// signs, drawn on a square of 24
const SIGNS = {
  back: '<path d="M19 12H5m6-6-6 6 6 6"/>',
  play: '<path class="full" d="M8 5.500 18.500 12 8 18.500z"/>',
  stop: '<rect class="full" x="6.500" y="6.500" width="11" height="11" rx="2"/>',
  again: '<path d="M5 12a7 7 0 1 0 2.300-5.200M5 4v4.500h4.500"/>',
  mic: '<rect class="full" x="9" y="3" width="6" height="11" rx="3"/><path d="M5.500 11.500a6.500 6.500 0 0 0 13 0M12 18v3"/>',
  micoff: '<path d="M9 9.500V11a3 3 0 0 0 5 2.200M15 10V6a3 3 0 0 0-5.600-1.500M5.500 11.500a6.500 6.500 0 0 0 10.300 5.300M18.500 11.500a6 6 0 0 1-.6 2.700M12 18v3M4 4l16 16"/>',
  book: '<path d="M12 6.500C10 5 7 4.500 3.500 4.500v13.500c3.500 0 6.500.5 8.500 2 2-1.500 5-2 8.500-2V4.500C17 4.500 14 5 12 6.500zM12 6.500V20"/>',
  ear: '<path class="full" d="M4 9.500v5h3.500L12 18.500v-13L7.500 9.500z"/><path d="M15.500 9a4.500 4.500 0 0 1 0 6M18 6.500a8 8 0 0 1 0 11"/>',
  lock: '<rect class="full" x="5" y="10.500" width="14" height="10" rx="3"/><path d="M8 10.500V8a4 4 0 0 1 8 0v2.500"/>',
  pen: '<path d="M5 19l1-4L16.500 4.500l3 3L9 18zM14 7l3 3"/>',
  done: '<path d="M5 12.500 10 17.500 19.500 7"/>',
  send: '<path d="M12 20V5m-6 6 6-6 6 6"/>',
  hold: '<path d="M9 6.500v11M15 6.500v11" stroke-width="3.200"/>',
  club: '<circle cx="9" cy="8.500" r="3.500"/><path d="M2.500 19.500c.4-4 2.700-6 6.500-6s6.100 2 6.500 6M15.500 5.200a3.500 3.500 0 0 1 0 6.600M18 14c2.200.8 3.300 2.600 3.500 5.500"/>',
  cross: '<path d="M7 7l10 10M17 7 7 17"/>',
  less: '<path d="M5 12h14"/>',
  plus: '<path d="M12 5v14M5 12h14"/>',
  next: '<path d="M9.500 5.500 16 12l-6.500 6.500"/>',
  bag: '<rect x="4" y="8" width="16" height="11.500" rx="2.500"/><path d="M9 8V6a1.500 1.500 0 0 1 1.500-1.500h3A1.500 1.500 0 0 1 15 6v2M4 13h16"/>',
  bowl: '<path class="full" d="M4 12h16c0 4.500-3 7.500-8 7.500S4 16.500 4 12z"/><path d="M9 8.500c-1-1.500 1-2 0-4M14 8.500c-1-1.500 1-2 0-4"/>',
  moon: '<path class="full" d="M19.500 14.500A8 8 0 0 1 9.500 4.500a8 8 0 1 0 10 10z"/>',
  clock: '<circle cx="12" cy="12" r="8"/><path d="M12 7.500V12l3 2"/>',
  give: '<path d="M12 15V4M7.500 8.500 12 4l4.500 4.500M5 12.500V19a1.500 1.500 0 0 0 1.500 1.500h11A1.500 1.500 0 0 0 19 19v-6.500"/>',
  copy: '<rect x="8.500" y="8.500" width="11" height="11.500" rx="2.500"/><path d="M15.500 8.500V6A2.500 2.500 0 0 0 13 3.500H7A2.500 2.500 0 0 0 4.500 6v7A2.500 2.500 0 0 0 7 15.500h1.500"/>',
  turn: '<path d="M5 9.500A7.500 7.500 0 0 1 18.500 8M19 14.500A7.500 7.500 0 0 1 5.500 16M18.800 3.800V8h-4.200M5.200 20.200V16h4.200"/>',
  more: '<circle class="full" cx="6" cy="12" r="1.600"/><circle class="full" cx="12" cy="12" r="1.600"/><circle class="full" cx="18" cy="12" r="1.600"/>',
  cards: '<rect x="4" y="8.500" width="13" height="11.500" rx="2.500"/><path d="M8 5h9.500a3 3 0 0 1 3 3v8.500"/>',
  people: '<path class="full" d="M4 18c0-4 2.200-6 5-6s5 2 5 6z"/><circle class="full" cx="9" cy="8" r="3"/><path d="M15.500 12.200c2.600 0 4.500 2 4.500 5.800M15 5.200a3 3 0 0 1 0 5.600"/>',
  seeking: '<path d="M4 10a12 12 0 0 1 16 0M7.500 13.700a7 7 0 0 1 9 0"/><circle class="full" cx="12" cy="17.500" r="1.200"/>',
};
const sign = (name) => svg('0 0 24 24', SIGNS[name], 'sign');

// the scalloped edge under the tree's crown
const edge = () => svg('0 0 390 40',
  `<g class="far">${dots([[30, 8, 24], [92, 12, 25], [150, 9, 22], [208, 13, 25], [266, 11, 23], [324, 13, 25], [378, 10, 23]])}</g>
   <g class="figs">${dots([[34, 20], [44, 16], [100, 24], [204, 26], [330, 24], [340, 19]], 4)}</g>
   <g class="near"><rect y="-34" width="390" height="36"/>${dots([[6, -2, 26], [60, 2, 28], [118, -2, 27], [176, 4, 28], [236, 0, 29], [294, 3, 27], [352, -1, 28], [396, 2, 22]])}</g>`, 'edge');

// a few leaves in a high crown, away from the words
const leaves = () => svg('0 0 390 280', [[374, 122, 20], [300, 176, -30], [340, 150, 40], [372, 196, 0], [288, 214, 25], [318, 224, -15], [356, 246, 30], [286, 252, 50], [246, 256, -20]]
  .map(([x, y, turn]) => `<path d="M-11 0q11-13 22 0q-11 13-22 0z" transform="translate(${x} ${y}) rotate(${turn})"/>`).join(''), 'leaves', 'preserveAspectRatio="xMaxYMax slice"');

// the voice: roots with a lamp at the end. "still": quiet; "open": beside the trunk
const hang = (x, long, i) => `<g class="r${i % 5}"><rect x="${x - 2.5}" y="-220" width="5" height="${long + 220}" rx="2.500"/><circle class="lamp" cx="${x}" cy="${long}" r="6.500"/></g>`;
const ROOTS = {
  wide: [[40, 62], [78, 88], [116, 70], [154, 98], [192, 76], [230, 102], [268, 72], [306, 92], [344, 64]],
  open: [[34, 66], [66, 90], [98, 72], [130, 98], [162, 78], [190, 60]],
};
const voice = (kind = 'wide', still = false) => svg('0 0 390 100',
  `<g class="roots">${ROOTS[kind].map(([x, long], i) => hang(x, still ? 46 + (long % 4) * 5 : long, i)).join('')}</g>`,
  `voice ${kind} ${still ? 'still' : ''}`);

// the tree as a small sign of who speaks
const svaram = () => svg('0 0 60 60',
  `<svg y="20" width="60" height="40" viewBox="0 20 60 40"><g class="roots">${[[7, 40], [17, 50], [43, 46], [53, 38]].map(([x, y], i) =>
    `<g class="r${i}"><rect x="${x - 2}" y="-10" width="4" height="${y + 10}" rx="2"/><circle class="lamp" cx="${x}" cy="${y}" r="4.800"/></g>`).join('')}</g></svg>
   <g class="trees"><path d="M25 22h10c0 14 1 26 7 36H18c6-10 7-22 7-36z"/>${dots([[11, 20], [22, 12], [38, 12], [49, 20]], 10.8)}<rect x="8" y="12" width="44" height="17" rx="8"/></g>`, 'svaram');

// the cover's picture: a mother in a teal sari and her boy, the sun, a house; on a square of 84 by 112
const coverart = (sun = [46, 26]) => `<circle cx="50" cy="${sun[0]}" r="${sun[1]}" fill="#FFC94D"/><path d="M0 90c18-10 50-12 84-3v50H0z" fill="#45184F"/>
  <path d="M66 88V66l8-8 8 8 6 0v22z" fill="#45184F"/><path d="M61 68l14-14 14 14z" fill="#8FD6D0"/><rect x="71" y="74" width="7" height="12" rx="1" fill="#FFC94D"/>
  <path d="M22 98C18 76 24 60 34 57c12 3 17 20 15 41-8 3-19 3-27 0z" fill="#17777C"/><path d="M27 63c4 10 12 18 22 22" fill="none" stroke="#FFC94D" stroke-width="3"/>
  <path d="M23 94c8 3 18 3 26 0" fill="none" stroke="#FFC94D" stroke-width="2.500"/><circle cx="35" cy="48" r="8.500" fill="#2B1033"/><circle cx="33" cy="57" r="5" fill="#2B1033"/>
  <path d="M29 57c2 2 6 3 9 1" stroke="#FFF8EC" stroke-width="2.200" stroke-dasharray="1 2.600" stroke-linecap="round" fill="none"/>
  <path d="M47 74c3 4 6 6 9 7" stroke="#8F5634" stroke-width="3.400" stroke-linecap="round" fill="none"/>
  <path d="M53 99c-1-14 2-20 6-21 5 1 8 8 7 21-4 2-9 2-13 0z" fill="#FFF8EC"/><circle cx="59.500" cy="72" r="6" fill="#2B1033"/>`;
const cover = () => svg('0 0 84 112', coverart(), 'cover', 'preserveAspectRatio="xMidYMax slice"');

// the whole book, standing: its cover with the title on it, and its pages at the side
const standing = (one, two, by) => svg('0 0 128 168', `<path d="M8 4h114a4 4 0 0 1 4 4v152a4 4 0 0 1-4 4H8z" fill="var(--leaf-edge)"/><path d="M122.500 8v152M119.500 8v152" stroke="var(--leaf)" stroke-width="1.500"/>
    <clipPath id="boards"><rect width="118" height="164" rx="5"/></clipPath><g clip-path="url(#boards)"><rect width="118" height="164" fill="var(--cover)"/>
    <g transform="translate(-1 -6) scale(1.430)">${coverart([63, 20])}</g><rect width="9" height="164" fill="#2B1033" opacity=".2"/></g>
    <text class="title" x="18" y="26">${one}</text><text class="title" x="18" y="${root.lang === 'kn' ? 49 : 47}">${two}</text><text class="author" x="18" y="155">${by}</text>`);

// the reader. Eyes: "closed"; mouth: "speaks"; arms: "chin" on a hand, "waves", "nohands"; "phones" on the ears; "back": in a second
// row, behind the wall
const hand = (x) => [0, 6.5, 13, 19.5].map((dx, i) => `<rect x="${x + dx}" y="${i % 3 ? 122 : 123}" width="6" height="${i % 3 ? 15 : 13}" rx="3" fill="var(--skin)"/>`).join('');
const reader = (...is) => {
  const has = (word) => is.includes(word), ink = 'fill="none" stroke="var(--hair)" stroke-linecap="round"';
  const eyes = has('closed') ? `<path d="M49 54q4 3.500 8 0M65 54q4 3.500 8 0" ${ink} stroke-width="2.200"/>`
    : `<g fill="var(--hair)">${has('up') ? dots([[54.5, 51.5], [70.5, 51.5]], 2.5) : dots([[53, 54], [69, 54]], 2.3)}</g>`;
  const mouth = has('speaks') ? '<path d="M54 64q7 2.500 14 0c0 6-3 9-7 9s-7-3-7-9z" fill="var(--hair)"/><path d="M57 70.500q4-3 8 0-4 4-8 0z" fill="#E0456B"/>'
    : `<path d="M55 66q6 5 12 0" ${ink} stroke-width="2"/>`;
  const phones = has('phones') ? `<path d="M34 50C32 20 46 5 62 5s31 13 29 45" fill="none" stroke="var(--cover)" stroke-width="5" stroke-linecap="round"/>
    <rect x="28" y="46" width="11" height="22" rx="5.500" fill="var(--cover)"/><rect x="85" y="46" width="11" height="22" rx="5.500" fill="var(--cover)"/>`
    : `<g fill="#E0456B">${dots([[40.5, 66], [82, 66]], 4)}</g>`;
  const right = has('chin') ? `<path d="M108 131 94 106" stroke="var(--you-low)" stroke-width="21" stroke-linecap="round"/><path d="M93 104 85 90" stroke="var(--skin)" stroke-width="12" stroke-linecap="round"/><circle cx="82" cy="82" r="9.500" fill="var(--skin)"/><path d="M76 80q5-3 10 0M76 85q5-3 10 0" ${ink} stroke-width="1.200" opacity=".35"/>`
    : has('waves') ? `<g class="waves"><path d="M100 112 112 82" stroke="var(--you-low)" stroke-width="19" stroke-linecap="round"/><path d="M113 78 117 60" stroke="var(--skin)" stroke-width="11" stroke-linecap="round"/><circle cx="118" cy="50" r="9" fill="var(--skin)"/><path d="M111 46l-4-9M116 42l-1-11M121.500 42l3-10M126 47l6-7" stroke="var(--skin)" stroke-width="5" stroke-linecap="round"/></g>`
    : hand(72);
  return svg(has('back') ? '0 0 120 160' : '0 0 120 138', `${has('back') ? '<rect x="14" y="128" width="94" height="32" fill="var(--you)"/>' : ''}
    <path d="M14 130C13 104 30 94 50 90c6 6 16 6 22 0 22 4 37 14 36 40v8H14z" fill="var(--you)"/>
    <g fill="#FFF8EC">${dots([[30, 112], [44, 104], [60, 110], [76, 104], [91, 112], [52, 120], [69, 120]], 2.6)}</g>
    <g class="head"><path d="M33 54C28 22 46 9 62 9c18 0 32 14 28 46 0 14-3 21-8 25H42c-6-5-9-13-9-26z" fill="var(--hair)"/>
    <path d="M53 68h16v20c-3 8-13 8-16 0z" fill="var(--skin)"/><path d="M53 76c5 4 11 4 16 0v-4H53z" fill="var(--hair)" opacity=".18"/>
    <ellipse cx="61" cy="51" rx="20" ry="24" fill="var(--skin)"/><path d="M39 50C38 29 50 19 63 20c14 1 21 12 20 30-9-3-15-9-18-16-6 9-15 15-26 16z" fill="var(--hair)"/>
    ${eyes}<path d="M49 47q4-3 8-1M65 46q4-2 8 1" ${ink} stroke-width="1.800"/><path d="M60 55l-2 7h3" ${ink} stroke-width="1.600" opacity=".7"/>
    ${mouth}<g fill="#E0456B" opacity=".38">${dots([[48, 62], [74, 62]], 4)}</g>${phones}</g>${has('nohands') ? '' : has('back') ? (has('waves') ? right : '') : hand(24) + right}`, 'person');
};

// Shyam, half behind the trunk; his hand holds the bark
const boy = () => `<g transform="translate(336 142) scale(1.120)"><path d="M-16 82C-20 40-14 22 0 20 16 22 21 40 18 82z" fill="#FFF8EC"/><path d="M-10 62q14 5 27 0" fill="none" stroke="#E9D3AE" stroke-width="2"/>
  <path d="M-6 78v28M9 78v28" stroke="#A5673D" stroke-width="6" stroke-linecap="round"/><circle r="19" fill="#A5673D"/><path d="M-20 1C-21-16-10-23 1-22 14-22 21-13 20 1 12-1 5-6 1-11-4-5-12 0-20 1z" fill="#2B1033"/>
  <path d="M6-21c4-6 9-7 12-5" stroke="#2B1033" stroke-width="3" fill="none" stroke-linecap="round"/><g fill="#2B1033">${dots([[1, 4], [12, 4]], 2.2)}</g>
  <path d="M3 13q4 2 8 0" stroke="#2B1033" stroke-width="2" fill="none" stroke-linecap="round"/><g fill="#E0456B" opacity=".5">${dots([[-3, 10], [13, 10]], 3.6)}</g></g>`;

// the view under the tree: the sun, the hill, the trunk. "boy": he hides there; "bare": no trunk
const view = (...is) => {
  const low = is.includes('low');
  return svg('0 0 390 300', `<circle class="sun" cx="${low ? 195 : 104}" cy="${low ? 196 : 176}" r="${low ? 124 : 96}"/>
    <path class="ground" d="M0 214c90-26 270-26 390 0v90H0z"/>
    ${is.includes('boy') || is.includes('bare') ? '' : '<path class="bark" d="M347-500h10l2 760h-14zM371-500h6l1 760h-9z"/>'}
    ${is.includes('boy') ? boy() : ''}
    ${is.includes('bare') ? '' : `<path class="bark" d="M200-500c10 250 14 640-28 820h166c-34-150-38-560-24-820z"/><path class="grain" d="M226-300c6 220 6 420-8 590M252-300c2 200 0 420 6 560M282-300c-4 200 0 400 16 530"/>`}
    ${is.includes('boy') ? `<g fill="#A5673D">${[164, 172, 180].map((y, i) => `<rect x="${i === 1 ? 292 : 295}" y="${y}" width="${i === 1 ? 21 : 18}" height="7" rx="3.500"/>`).join('')}</g>` : ''}`, 'view');
};

// the night is over: she holds the closed book to her
const holding = () => svg('0 0 120 138', `<svg width="120" height="138" viewBox="0 0 120 138">${reader('closed', 'nohands')}</svg>
  <g transform="translate(37 76) rotate(-3 24 60)"><rect x="1" y="1.500" width="50" height="62" rx="2" fill="var(--leaf-edge)"/><svg width="48" height="64" viewBox="0 0 84 112"><rect width="84" height="112" rx="5" fill="var(--cover)"/>${coverart()}<rect width="6" height="112" fill="#2B1033" opacity=".2"/></svg></g>
  <g fill="var(--skin)">${[0, 1, 2, 3].map((i) => `<rect x="${i % 3 ? 29 : 31}" y="${100 + i * 6.5}" width="${i % 3 ? 17 : 14}" height="6" rx="3"/><rect x="${i % 3 ? 78 : 79}" y="${97 + i * 6.5}" width="${i % 3 ? 17 : 14}" height="6" rx="3"/>`).join('')}</g>`, 'person');

// a night is a moon: read, with its own picture; not here yet, only its edge
const moon = (kind) => svg('0 0 120 120', kind === 'read' ? `<clipPath id="disc"><circle cx="60" cy="60" r="56"/></clipPath><circle cx="60" cy="60" r="58" fill="var(--moon)"/>
    <g clip-path="url(#disc)"><path d="M0 92c36-12 84-12 120 0v30H0z" fill="var(--friend-1)"/><path d="M50 40c4 22 2 42-10 62h42c-12-20-14-40-10-62z" fill="#6C2F7C"/><path d="M57 60c0 14-1 26-5 36M65 60c0 14 1 26 5 36" stroke="#45184F" stroke-width="2" fill="none" stroke-linecap="round"/>
    <g fill="#6C2F7C">${[[22, 74], [32, 82], [90, 80], [100, 72]].map(([x, y]) => `<rect x="${x - 1.5}" y="40" width="3" height="${y - 40}" rx="1.500"/>`).join('')}</g><g fill="#45184F">${dots([[18, 44, 13], [34, 34, 16], [52, 28, 16], [70, 28, 16], [88, 34, 16], [103, 45, 12]])}<rect x="20" y="36" width="82" height="16"/>${dots([[30, 50], [48, 52], [66, 53], [84, 51]], 10)}</g><g fill="#FF7F94">${dots([[38, 62], [57, 64], [94, 60]], 3)}</g></g>`
  : '<circle class="awaited" cx="60" cy="60" r="56"/>', 'moon');

// the boy, on his way round the tree
const walking = `<path d="M-6 64l-9 18M8 62l10 18" stroke="#A5673D" stroke-width="6.500" stroke-linecap="round"/><path d="M-17 64C-19 36-14 22 0 20 16 22 20 40 18 64z" fill="#FFF8EC"/><path d="M-14 34c-8 6-12 12-14 20M15 34c8 3 14 2 20-4" stroke="#A5673D" stroke-width="6" stroke-linecap="round" fill="none"/>
  <circle r="19" fill="#A5673D"/><path d="M-20 1C-21-16-10-23 1-22 14-22 21-13 20 1 12-1 5-6 1-11-4-5-12 0-20 1z" fill="#2B1033"/><path d="M6-21c4-6 9-7 12-5" stroke="#2B1033" stroke-width="3" fill="none" stroke-linecap="round"/><g fill="#2B1033"><circle cx="2" cy="3" r="2.200"/><circle cx="13" cy="3" r="2.200"/></g>
  <path d="M1 10q6 7 12 0z" fill="#FFF8EC" stroke="#2B1033" stroke-width="1.800" stroke-linejoin="round"/><circle cx="-4" cy="9" r="4" fill="#E0456B" opacity=".5"/>`;
// the ground of the picture to send: the hill, the trunk, the boy going round it
const backdrop = () => svg('0 0 346 210', `<circle class="sun" cx="82" cy="112" r="78"/><path class="bark" d="M212-600c6 300 8 620-18 814h128c-28-170-34-510-20-814z"/><path class="grain" d="M232-400c3 220 3 400-6 590M254-400c2 200 0 400 5 580M280-400c-2 200 0 380 12 540"/><path class="ground" d="M0 150c90-22 256-22 346 0v64H0z"/><g transform="translate(296 66) scale(.92)">${walking}</g>`, 'backdrop', 'preserveAspectRatio="xMidYMax slice"');

// the voice on the paper: five dabs of the brush on a square of 24. It is heard: they rise and fall. It stands: they have sunk to a row of dots.
// It thinks: the dots are lifted in turn (sheet.css, .voice-of)
const VOICE = {
  heard: ['M3.4 9.8 3.7 14.4', 'M7.7 7.2 7.9 16.6', 'M12.2 4.2 11.9 19.6', 'M16.3 7.8 16.5 16.2', 'M20.6 10 20.4 14'],
  stands: ['M3.6 12h.01', 'M7.8 12h.01', 'M12 12h.01', 'M16.2 12h.01', 'M20.4 12h.01'],
  thinks: ['M3.6 12h.01', 'M7.8 11.9l.02.2', 'M12 11.6l.02.8', 'M16.2 11.9l.02.2', 'M20.4 12h.01'],
};
const MOVES = { heard: 'heard-now', stands: 'stands-still', thinks: 'thinks-now' };
const voiceOf = (how) => svg('0 0 24 24', VOICE[how].map((d) => `<path d="${d}"/>`).join(''), `voice-of ${MOVES[how]}`, 'data-key="voice-of"');

export { coverart, dots, hand, hang, reader, svg };

const NAMES = { sign, edge, leaves, voice, voiceOf, svaram, cover, standing, reader, view, holding, moon, backdrop };

/** draw("sign", "mic"): one drawing as markup. */
export const draw = (name, ...how) => html([NAMES[name](...how)]);
