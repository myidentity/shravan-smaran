// The covers of the books that were written in a language of India: what each shows is something one sees in it, never its writer, a god or a saint, and nothing of how it ends.
// On 84 by 112; `covers.js` says what a row holds.

import { dots } from "../alone/parts.js";

const NIGHT = "#2B1033", PLUM = "#45184F", CREAM = "#FFF8EC", SUN = "#FFC94D", ROSE = "#F9A8B8", LILAC = "#CDB9F0";
const many = (list, one) => list.map((each, k) => one(...[each].flat(), k)).join("");

/** A white palace alone over a long stair that goes down into the river, at dusk. Nobody is on the stair. */
const palace = () => {
  const arch = (x, y, wide, high) => `<path d="M${x} ${y}v-${high}a${wide / 2} ${wide / 2} 0 0 1 ${wide} 0v${high}z"/>`;
  const stairs = many([0, 1, 2, 3, 4, 5], (k) => `<rect x="${31 - k * 4.8}" y="${71 + k * 3.7}" width="${22 + k * 9.6}" height="3.800" fill="${k % 2 ? LILAC : CREAM}"/>`);
  return `<circle cx="42" cy="66" r="25" fill="${ROSE}"/><path d="M-20 86c22-9 38-15 48-15h28c10 0 26 6 48 15v44H-20z" fill="#31226B"/>
    <g fill="${CREAM}"><path d="M11 56h62v3h-2v13H13V59h-2z"/><path d="M29 50h26v22H29zM27 48h30v3H27zM34 48c0-8.500 16-8.500 16 0z"/>
    <path d="M13 56v-5h1.500v5zM22 56v-5h1.500v5zM60.500 56v-5H62v5zM69.500 56v-5H71v5zM12 51.500c0-6.500 12.500-6.500 12.500 0zM59.500 51.500c0-6.500 12.500-6.500 12.500 0z"/></g>
    <g fill="#31226B">${arch(37, 71, 10, 11)}${many([16.5, 22.5, 57.5, 63.5], (x) => arch(x, 70, 4, 5.5))}${many([31, 50], (x) => arch(x, 59, 3, 3.5))}</g>${stairs}
    <path d="M-20 93h124v40H-20z" fill="#1E1450"/>`;
};

/** One boat with its sail full, on a wide river. */
const boat = () => `<circle cx="58" cy="58" r="17" fill="#8FD6D0"/><path d="M-20 87c30-5 90-5 124 0v47H-20z" fill="#0B4147"/><g transform="translate(0 -3)">
  <path d="M40 38v50" stroke="${NIGHT}" stroke-width="2.600" stroke-linecap="round"/><path d="M37 41C22 48 14 62 15 80c8-3 15-3 22 0z" fill="#F2A51F"/><path d="M43 39c15 6 24 22 24 42-8-4-16-4-24-1z" fill="${SUN}"/>
  <path d="M43.600 53c8-1 14 0 19 3M43.300 66c9-2 16-1 22 2" stroke="#E08E12" stroke-width="2.400" fill="none"/>
  <path d="M8 82c12 5 54 6 70-3-3 12-10 17-20 17H27C17 96 10 91 8 82z" fill="${NIGHT}"/><path d="M12 87c14 4 46 4 60-1" stroke="#CC2B56" stroke-width="2.200" fill="none" stroke-linecap="round"/></g>`;

/** A white cow of the plains, with her hump, a red cord and a bell. */
const cow = () => `<path d="M-20 92c30-6 90-6 124 0v36H-20z" fill="${PLUM}"/>
  <path d="M13 62C7 68 9 78 7 86" stroke="${CREAM}" stroke-width="2.600" fill="none" stroke-linecap="round"/><path d="M5 84h4.500l-1 8H5.500z" fill="${NIGHT}"/>
  <g fill="#E9D3AE"><path d="M22 76h6v21h-6zM47 76h6v21h-6z"/></g>
  <path d="M12 62c1-5 7-6 14-6h13c3 0 4-3 6-6 4-5 11-4 12 2 0 3 2 4 5 5l6 13c-2 8-8 11-13 12v15h-7V82H21v15h-7V80c-3-5-3-12-2-18z" fill="${CREAM}"/>
  <path d="M36 82c0 4-9 4-9 0z" fill="#F9A8B8"/><path d="M59 53c6-5 13-4 16 2l4 13c0 5-7 6-10 3l-10-9z" fill="${CREAM}"/><path d="M79 67c1 5-8 6-10 3 1-3 5-5 10-3z" fill="#F9A8B8"/>
  <path d="M63 52c-6-5-7-12-3-17 0 6 3 10 8 14zM70 50c-1-6 2-11 7-13-2 5-2 9-1 14z" fill="${NIGHT}"/><path d="M62 54c-6-2-10 0-12 3 4 3 9 3 13 1z" fill="#E9D3AE"/><circle cx="70" cy="58" r="1.700" fill="${NIGHT}"/>
  <path d="M55 57c0 8 4 14 11 16" stroke="#CC2B56" stroke-width="3" fill="none" stroke-linecap="round"/><path d="M58 72c0-4 6-4 6 0l1 4h-8z" fill="${SUN}" stroke="${NIGHT}" stroke-width=".8"/>`;

/** The monkey rides over the river on the crocodile's back, with a fruit for him. */
const riders = () => `<path d="M-20 84c30-4 90-4 124 0v46H-20z" fill="#0D4F55"/>
  <path d="M34 62C22 60 20 48 28 44c5-2 8 3 4 6" stroke="#6B3F22" stroke-width="3" fill="none" stroke-linecap="round"/><path d="M33 78c-4-10-1-19 7-20 9 0 12 9 10 20z" fill="#8F5634"/>
  <path d="M48 64c5 1 9-2 11-8" stroke="#8F5634" stroke-width="4.200" fill="none" stroke-linecap="round"/><circle cx="60" cy="52" r="4.500" fill="#CC2B56"/><path d="M60 48c1-3 3-4 5-4" stroke="#1E6B4A" stroke-width="1.800" fill="none" stroke-linecap="round"/>
  <g fill="#8F5634">${dots([[33.5, 49, 3.6], [50, 49, 3.6], [41.700, 48, 8.600]])}</g><path d="M36 49c0-5 4-5 6-3 2-2 6-2 6 3 0 5-3 7-6 7s-6-2-6-7z" fill="#F4DCAE"/><g fill="${NIGHT}">${dots([[39.500, 48.500], [44.500, 48.500]], 1.1)}</g>
  <path d="M39.500 52q2.500 1.800 5 0" stroke="${NIGHT}" stroke-width="1.100" fill="none" stroke-linecap="round"/><path d="M37 76c-1 5 3 8 8 8" stroke="#6B3F22" stroke-width="4.200" fill="none" stroke-linecap="round"/>
  <path d="M1 66c1 9 8 12 17 9 12-4 27-4 38-1 2-5 8-5 9-1l15 5c5 2 5 9 0 10H18C7 88-1 80 1 66z" fill="#17777C"/><path d="M11 77l3-5 4 4 4-5 4 4 4-5 3 4z" fill="#17777C"/><circle cx="60.500" cy="74.500" r="1.700" fill="${CREAM}"/><circle cx="60.800" cy="74.500" r=".9" fill="${NIGHT}"/>
  <path d="M60 82h22" stroke="${NIGHT}" stroke-width="1.200" stroke-linecap="round"/><path d="M63 82l1.500 3 1.500-3 1.500 3 1.500-3 1.500 3 1.500-3 1.500 3 1.500-3 1.500 3 1.500-3z" fill="${CREAM}"/>
  <path d="M-4 90c6-3 10 2 16 0s10-3 16 0 10 2 16 0 10-3 16 0 10 2 16 0 8-2 12 0" stroke="#8FD6D0" stroke-width="1.800" fill="none" stroke-linecap="round"/>`;

/** Two palm leaves on one cord: four words scratched on the first and three on the second, as in every couplet; and the iron pen. */
const leaves = () => {
  const leaf = (y, words) => `<path d="M1 ${y}h80q3 6 0 13H1q-3-6 0-13z" fill="#EFD9A9"/><path d="M1 ${y + 11.4}h80" stroke="#C99A4E" stroke-width="1.600"/>
    ${words.map(([x, long]) => `<path d="M${x} ${y + 5.500}h${long}" stroke="${NIGHT}" stroke-width="3" stroke-linecap="round" stroke-dasharray="3.400 1.800 1.500 1.900"/>`).join("")}`;
  return `<path d="M-20 94c30-5 90-5 124 0v40H-20z" fill="#3D0C22"/><g transform="rotate(-9 42 70)"><path d="M3 66h77v21H3z" fill="#A9682A"/><path d="M3 85h77" stroke="#C99A4E" stroke-width="1.600"/>
    ${leaf(51, [[9, 11], [25, 7], [46, 12], [64, 10]])}${leaf(69, [[9, 9], [23, 10], [46, 14]])}<path d="M39 47v44" stroke="#CC2B56" stroke-width="2.200" stroke-linecap="round"/><g fill="${NIGHT}">${dots([[39, 57], [39, 75]], 2)}</g>
    <path d="M39 91c-1 5-6 6-6 10M39 91c2 4 6 4 7 9" stroke="#CC2B56" stroke-width="2" fill="none" stroke-linecap="round"/></g><path d="M80 44 61 86" stroke="#8FD6D0" stroke-width="3.400" stroke-linecap="round"/><path d="M61.600 84.500 58 93" stroke="${CREAM}" stroke-width="1.800" stroke-linecap="round"/><circle cx="80" cy="44" r="3.200" fill="${SUN}"/>`;
};

/** A stage: between the curtains an empty wedding seat, and on it a purse. */
const stage = () => `<path d="M-20 90h124v44H-20z" fill="${PLUM}"/><path d="M-20 90h124v3H-20z" fill="#A94F22"/>
  <path d="M-20-20h33c6 40 3 80-12 112h-21z" fill="#8E1B3C"/><path d="M104-20H71c-6 40-3 80 12 112h21z" fill="#8E1B3C"/><path d="M5-20c4 40 2 76-8 108M79-20c-4 40-2 76 8 108" stroke="#6B1230" stroke-width="2.200" fill="none"/>
  <path d="M1 76l11 4M83 76l-11 4" stroke="${SUN}" stroke-width="3.400" stroke-linecap="round"/><g fill="${SUN}">${dots([[4, 42], [11, 46], [18.500, 49], [26, 51], [34, 52], [50, 52], [58, 51], [65.500, 49], [73, 46], [80, 42]], 3.8)}</g><g fill="${CREAM}">${dots([[7.500, 44], [22, 50.500], [42, 53], [62, 50.500], [76.500, 44]], 3.4)}</g>
  <path d="M42 56v5" stroke="#1E6B4A" stroke-width="2.200" stroke-linecap="round"/><path d="M20 84h44v4H20z" fill="${SUN}"/><path d="M24 88h5v5h-5zM55 88h5v5h-5z" fill="#E08E12"/>
  <path d="M36 65c-10 5-13 14-9 20h30c4-6 1-15-9-20z" fill="${CREAM}"/><path d="M34 60c3 2 13 2 16 0l-3 6H37z" fill="${CREAM}"/><path d="M36 65.500h12" stroke="#17777C" stroke-width="2.800" stroke-linecap="round"/><circle cx="42" cy="75.500" r="5.200" fill="#F2A51F"/><circle cx="42" cy="75.500" r="2.600" fill="#E08E12"/>
  <g fill="#F2A51F" stroke="#E08E12" stroke-width="1">${dots([[62, 82, 3], [67, 87.500, 3]])}</g>`;

/** The night lily opens on the water under the full moon: the two of the story have their names from them. */
const lily = () => {
  const petal = (turn, high, colour) => `<path d="M0 0C-7-8-6-${high - 4} 0-${high} 6-${high - 4} 7-8 0 0z" fill="${colour}" transform="translate(42 90) rotate(${turn})"/>`;
  return `<circle cx="42" cy="63" r="23" fill="${CREAM}"/><g fill="#E9DFF5">${dots([[34, 56, 4], [50, 52, 2.6], [31, 67, 2.4]])}</g><path d="M-20 80c30-3 90-3 124 0v54H-20z" fill="#12163F"/>
    <path d="M30 83.500h24M22 87h10M54 87h9" stroke="${CREAM}" stroke-width="1.600" stroke-linecap="round" opacity=".7"/><path d="M4 91c6-5 22-5 28 0-4 5-22 5-28 0zM54 92c5-4 19-4 25 0-4 4-20 4-25 0z" fill="#1E6B4A"/>
    ${petal(-68, 21, "#F9A8B8")}${petal(68, 21, "#F9A8B8")}${petal(-40, 25, "#FF7F94")}${petal(40, 25, "#FF7F94")}${petal(-19, 27, "#F9A8B8")}${petal(19, 27, "#F9A8B8")}${petal(0, 28, CREAM)}<path d="M35 90c0-5 14-5 14 0z" fill="${SUN}"/>`;
};

/** She reads. White cloth with a gold border, jasmine in her hair. */
const reads = () => `<path d="M68 38v10" stroke="${SUN}" stroke-width="1.800"/><path d="M61 55c0-5 3-7 7-7s7 2 7 7z" fill="#E08E12"/><path d="M58 55h20c-1 4-5 6-10 6s-9-2-10-6z" fill="${SUN}"/><path d="M78 54c-3-3 0-6 1-8 2 3 3 6-1 8z" fill="${CREAM}"/>
  <path d="M8 100c-1-17 7-25 20-27h11c11 2 17 11 17 27z" fill="${CREAM}"/><path d="M39 73c-1 10-9 19-24 25" stroke="${SUN}" stroke-width="3.400" fill="none"/><path d="M29 64h10v9c-2 4-8 4-10 0z" fill="#A5673D"/>
  <path d="M36 45c8 1 11 6 11 11l3 5-3 1.200c0 5-2 7-7 6.800l-7-1z" fill="#B9774A"/><path d="M41.500 57.500q2.500 1.600 4.500.6" stroke="${NIGHT}" stroke-width="1.300" fill="none" stroke-linecap="round"/><path d="M43 47c-6-7-20-5-22 6-1 8 3 14 9 15 5-1 5-9 7-12 3-3 6-4 6-9z" fill="${NIGHT}"/><circle cx="19.500" cy="62" r="7.500" fill="${NIGHT}"/>
  <g fill="${CREAM}">${dots([[24, 54.500], [25.500, 58.500], [26.500, 62.500], [25.500, 66.500], [22.500, 69.500]], 2)}</g><circle cx="35.500" cy="63" r="1.600" fill="${SUN}"/>
  <path d="M50 90c5 0 9-2 13-6" stroke="#B9774A" stroke-width="5" fill="none" stroke-linecap="round"/><path d="M63 88 48 80l1-14 15 8 15-9 1 14z" fill="#CC2B56"/><path d="M64 84.500 50.500 77l.5-12L64 72z" fill="${CREAM}"/><path d="M64 84.500 77.500 77l-.5-12L64 72z" fill="#F4E6CB"/><path d="M54 69.500l7 3.700M54 73l7 3.700M67 73.200l7-4M67 76.700l7-4" stroke="#A98BB2" stroke-width="1.200" stroke-linecap="round"/><path d="M-20 92c30-3 90-3 124 0v42H-20z" fill="#0B3A29"/>`;

/** Six fields and a third of one, a hut and a palm behind them. */
const fields = () => {
  const plot = (points, colour) => `<path d="M${points}z" fill="${colour}"/>`;
  const rice = (list) => `<g stroke="#1E6B4A" stroke-width="1.300" stroke-linecap="round" fill="none">${list.map(([x, y]) => `<path d="M${x} ${y}v-4M${x} ${y}l-2.400-3M${x} ${y}l2.400-3"/>`).join("")}</g>`;
  return `<circle cx="66" cy="50" r="9" fill="${SUN}"/><path d="M-20 60c30-4 90-4 124 0v20H-20z" fill="${PLUM}"/>
    <path d="M10 50h13v9H10z" fill="#A94F22"/><path d="M6 52 16.500 42 27 52z" fill="#F2A51F"/><path d="M14.500 54h4v5h-4z" fill="${NIGHT}"/><path d="M45 60c0-5-1-8-3-11" stroke="#8F5634" stroke-width="2.400" fill="none" stroke-linecap="round"/><g fill="#1E6B4A" transform="translate(1 7)"><path d="M41 42c-6-5-11-3-13 1 5-2 9-1 13-1zM41 42c-1-7 3-10 8-9-4 2-6 5-8 9zM41 42c5-4 11-2 12 3-4-3-8-3-12-3zM41 42c-5-7-9-6-11-4 4 0 8 1 11 4z"/></g>
    ${plot("9 61 34 61 31 68 3 68", "#B3C944")}${plot("36 61 60 61 63 68 33 68", SUN)}${plot("2 70 30.500 70 27 80-6 80", "#4F8A3A")}${plot("32.500 70 64 70 68 80 29 80", "#B3C944")}${plot("-8 82 26.500 82 22 93-18 93", SUN)}${plot("28.500 82 69 82 74 93 24 93", "#67A34F")}${plot("71.500 82 104 82 104 93 76.500 93", "#F2A51F")}
    ${rice([[10, 78], [18, 78], [4, 78], [39, 90], [50, 90], [61, 90], [42, 78.500], [53, 78.500]])}<path d="M-20 93h124v40H-20z" fill="${PLUM}"/>`;
};

/** Two rivers meet, and one goes on; a round boat is where they meet. */
const rivers = () => `<path d="M-20 60c30-10 94-10 124 0v40H-20z" fill="#B3C944"/><path d="M14 57c16-5 40-5 56 0L45 84h-6z" fill="#4F8A3A"/><path d="M-20 80c18 0 34 4 46 14H-20zM104 80c-18 0-34 4-46 14h46z" fill="#4F8A3A"/>
  <path d="M-10 60c26-2 40 10 47 40M-10 60" stroke="#2A75AD" stroke-width="15" fill="none"/><path d="M94 60C68 58 54 70 47 100" stroke="#17777C" stroke-width="15" fill="none"/><path d="M-20 96c28 0 44-3 52-13 6 4 14 4 20 0 8 10 24 13 52 13v40H-20z" fill="#123A5C"/>
  <path d="M1 58q3.500-2.500 7 .5t7 1.500M9 65q3.500-2 6.500 1t6.500 2.500M22 71q3 .5 5 3.500t5 4" stroke="#8FC5EE" stroke-width="1.700" fill="none" stroke-linecap="round"/><path d="M83 58q-3.500-2.500-7 .5t-7 1.500M75 65q-3.500-2-6.500 1T62 68.500M62 71q-3 .5-5 3.500t-5 4" stroke="#8FD6D0" stroke-width="1.700" fill="none" stroke-linecap="round"/><g fill="#1E6B4A">${dots([[36, 59, 4], [48, 59, 4], [42, 55.500, 5]])}</g><path d="M42 58v9" stroke="#6B3F22" stroke-width="2.400" stroke-linecap="round"/>
  <path d="M31 83c4 3 18 3 22 0-1 7-5 9.500-11 9.500S32 90 31 83z" fill="${NIGHT}"/><ellipse cx="42" cy="83" rx="11" ry="2.800" fill="#C0652F"/><path d="M44 82 55 67" stroke="${CREAM}" stroke-width="1.800" stroke-linecap="round"/>`;

/** The brass pot that is filled at the pond. */
const pot = () => `<g transform="translate(0 -2)"><circle cx="42" cy="68" r="27" fill="#3D97D8"/><path d="M-20 84h124v50H-20z" fill="#123A5C"/><path d="M8 86h68v7H8z" fill="#8FC5EE"/><path d="M8 86h68v2.500H8z" fill="${CREAM}"/>
  <path d="M29 47c3-3 23-3 26 0 1 3-3 4-5 5v4c10 3 16 9 16 17 0 8-6 13-12 14H30c-6-1-12-6-12-14 0-8 6-14 16-17v-4c-2-1-6-2-5-5z" fill="${SUN}"/><path d="M50 52v4c10 3 16 9 16 17 0 8-6 13-12 14h-8c8-3 12-8 12-15 0-8-6-13-14-16v-4z" fill="#E08E12"/>
  <path d="M33 55h17" stroke="#A9682A" stroke-width="2" stroke-linecap="round"/><path d="M19 71c10 4 36 4 46 0" stroke="#A9682A" stroke-width="2" fill="none"/><path d="M26 68c1-4 4-7 8-8" stroke="${CREAM}" stroke-width="3" fill="none" stroke-linecap="round"/>
  <path d="M29 47c4 2 22 2 26 0" stroke="#A9682A" stroke-width="1.600" fill="none"/></g>`;

/** The spinning wheel. */
const wheel = () => `<path d="M-20 91h124v44H-20z" fill="#4A2A17"/><g stroke="#8F5634" stroke-width="2.200">${[0, 30, 60, 90, 120, 150].map((turn) => `<path d="M10 68h40" transform="rotate(${turn} 30 68)"/>`).join("")}</g>
  <circle cx="30" cy="68" r="20" fill="none" stroke="#A5673D" stroke-width="4.400"/><path d="M27 68h6l4 22H23z" fill="#6B3F22"/><circle cx="30" cy="68" r="4" fill="${SUN}"/><path d="M4 87h74v4.500H4z" fill="#6B3F22"/><path d="M66 68h4.500v20H66z" fill="#6B3F22"/>
  <path d="M30 48.500 68 70M30 88 68 73" stroke="#CC2B56" stroke-width="1.300"/><path d="M58 71.500h23" stroke="${NIGHT}" stroke-width="2" stroke-linecap="round"/><path d="M71 67.500h7l1.500 4-1.500 4h-7z" fill="${CREAM}" stroke="#C99A4E" stroke-width="1.200"/><path d="M80 71c-3-8-9-12-16-15" stroke="#C99A4E" stroke-width="1.600" fill="none"/>
  <g fill="#FFFFFF" stroke="#D9C6A2" stroke-width="1">${dots([[56, 53, 5], [63.500, 50.500, 5.500], [62, 57, 4.500]])}</g>`;

/** A boy before the merry-go-round at the fair. */
const fair = () => {
  const stripes = many([0, 1, 2, 3, 4, 5], (k) => `<path d="M42 40 ${6 + k * 12} 55h12z" fill="${k % 2 ? CREAM : SUN}"/>`);
  return `<path d="M-20 92c30-5 90-5 124 0v42H-20z" fill="${PLUM}"/><path d="M40 52h4v42h-4z" fill="#A9682A"/>${stripes}<path d="M6 55a6 5 0 0 0 12 0 6 5 0 0 0 12 0 6 5 0 0 0 12 0 6 5 0 0 0 12 0 6 5 0 0 0 12 0 6 5 0 0 0 12 0z" fill="#8E1B3C"/><path d="M42 40v-3l6 1.500z" fill="${NIGHT}" stroke="${NIGHT}" stroke-width="1"/>
    <path d="M17 58v26M66 58v26" stroke="${NIGHT}" stroke-width="1.800"/><path d="M7 72c0-3 3-4 6-4h7c1-5 4-8 8-7l3 5-4 2c0 5-2 8-5 9l1 9h-3l-2-8h-5l-2 8H8l1-9c-2-1-2-3-2-5z" fill="${CREAM}"/><path d="M12 68h8l-1 4h-6z" fill="#17777C"/>
    <path d="M55 72c0-4 3-4 5-4 1-5 6-5 7 0 5 0 5-4 6-7 1-2 5-2 6 0l-3 2c0 7-2 11-6 13l1 10h-3l-2-9h-5l-2 9h-3l1-10c-2-1-2-2-2-4z" fill="#F2A51F"/><path d="M60 68c2 2 5 2 7 0v4h-7z" fill="#17777C"/>
    <path d="M33 98c-1-13 2-19 9-20 7 1 10 7 9 20z" fill="#8FD6D0"/><path d="M34 82l-3 9M50 82l3 9" stroke="#A5673D" stroke-width="3" stroke-linecap="round"/><circle cx="42" cy="73.500" r="6.500" fill="${NIGHT}"/><path d="M35 73c0-9 14-9 14 0-4 1.500-10 1.500-14 0z" fill="${CREAM}"/>`;
};

/** A fawn of the forest lies under the jasmine. */
const fawn = () => `<path d="M-20 90c30-6 90-6 124 0v44H-20z" fill="#1F4D2B"/><path d="M74 34c6 10 4 26-2 36" stroke="#1E6B4A" stroke-width="2.400" fill="none" stroke-linecap="round"/><g fill="#1E6B4A">${many([[76, 44, 30], [68, 54, -160], [77, 60, 20], [66, 68, -200]], (x, y, turn) => `<path d="M0 0q6-6 12 0-6 6-12 0z" transform="translate(${x} ${y}) rotate(${turn})"/>`)}</g>
  <g fill="${CREAM}">${dots([[72, 42, 3], [79, 52, 3], [70, 62, 3], [75, 72, 3]])}</g>
  <path d="M12 82c0-9 9-13 20-13 6 0 9-3 11-8l2-8 12 3c-1 10 0 18-3 25-2 6-6 10-14 10H20c-5 0-8-4-8-9z" fill="#C0652F"/><path d="M14 76c-5-1-7-5-6-8 4 0 7 3 8 6z" fill="${CREAM}"/><path d="M22 91c10 2 26 2 34-1 3-1 6-1 8 1" stroke="#8F3F18" stroke-width="4.600" fill="none" stroke-linecap="round"/>
  <path d="M42 50c-7 0-12-3-13-8 6-1 12 1 16 5zM55 48c3-5 8-8 13-7 0 5-5 9-11 10z" fill="#C0652F"/><path d="M40 48c-4-1-7-3-8-5 4 0 7 1 10 4zM58 48.500c2-3 5-5 8-5-1 3-4 5-7 6z" fill="${ROSE}"/><path d="M42 50c2-5 13-5 15 1 1 5-1 9-2 12-1 4-7 4-9 0-2-4-4-8-4-13z" fill="#C0652F"/><path d="M47 62c1-2 7-2 8 .5-1 4-7 4-8-.5z" fill="${NIGHT}"/>
  <g fill="${NIGHT}">${dots([[45.500, 54], [55, 55]], 1.7)}</g><g fill="${CREAM}">${dots([[22, 76], [28, 73.500], [34, 75], [40, 72], [26, 81], [33, 82], [40, 80], [46, 76]], 1.6)}</g>`;

/** He goes with his sack on his shoulder, tall, and a little girl beside him. */
const pedlar = () => `<circle cx="42" cy="66" r="27" fill="${CREAM}" opacity=".55"/><path d="M-20 91c30-5 90-5 124 0v44H-20z" fill="${PLUM}"/><path d="M29 94h7l1-10h5l1 10h7V78H29z" fill="${CREAM}"/>
  <path d="M25 86c-1-16 2-27 9-29h11c7 2 10 13 9 29-9 3-20 3-29 0z" fill="#2A5C86"/><path d="M35 57h9v-5h-9z" fill="#B9774A"/><path d="M31 47c0-7 17-7 17 0 1 4-3 6-8.500 6S30 51 31 47z" fill="#F2A51F"/><path d="M32 45c5 3 11 3 15-1M31 49c6 2 12 2 17-2" stroke="#E08E12" stroke-width="1.500" fill="none"/><path d="M46 50c4 3 4 9 3 13l-5-1c1-4 0-8-2-10z" fill="#F2A51F"/>
  <path d="M33 58C20 54 8 61 8 73c0 9 8 13 16 12 9-1 13-8 12-15-1-5-1-9-3-12z" fill="#8F5634"/><path d="M33 58c-3-1-6-1-8 0l6 6z" fill="#6B3F22"/><path d="M14 68c4-5 9-6 14-4" stroke="#6B3F22" stroke-width="1.800" fill="none" stroke-linecap="round"/><path d="M50 63c4 6 6 10 9 14" stroke="#2A5C86" stroke-width="6" fill="none" stroke-linecap="round"/><circle cx="60.500" cy="79" r="2.800" fill="#B9774A"/>
  <path d="M62 80l4 2" stroke="#A5673D" stroke-width="2.600" stroke-linecap="round"/><path d="M61 92c0-8 3-12 7-12s7 4 7 12z" fill="#CC2B56"/><path d="M65 91v3M71 91v3" stroke="#A5673D" stroke-width="2.600" stroke-linecap="round"/><circle cx="68" cy="75" r="5.500" fill="${NIGHT}"/><path d="M72 77c4 0 5 4 3 7" stroke="${NIGHT}" stroke-width="2.600" fill="none" stroke-linecap="round"/><circle cx="73" cy="77.500" r="1.700" fill="${SUN}"/>`;

/** A palanquin waits by a coconut palm, its curtain drawn, and before it stands a bare twig with long thorns. Nobody is there. */
const palanquin = () => {
  const frond = ([turn, long]) => `<path d="M0 0C${long * 0.4} ${-long * 0.34} ${long * 0.82} ${-long * 0.2} ${long} ${long * 0.24}C${long * 0.74} ${long * 0.02} ${long * 0.36} ${long * 0.02} 0 4z" transform="rotate(${turn})"/>`;
  const thorn = ([x, y, dx, dy]) => `<path d="M${x} ${y - 1.4}L${x + dx} ${y + dy}L${x} ${y + 1.4}z"/>`;
  return `<circle cx="20" cy="66" r="19" fill="${SUN}"/><path d="M-20 91c34-5 90-5 124 0v43H-20z" fill="#2B1033"/>
    <path d="M72 94c1-12-1-23-5-34" stroke="#8F5634" stroke-width="5" fill="none" stroke-linecap="round"/><path d="M69.500 88h5.500M69.500 81h5M68.500 74h5M66.500 67h5" stroke="#6B3F22" stroke-width="1.300"/>
    <g transform="translate(66 58)"><g fill="#B3C944">${[[-196, 17], [-150, 17], [-32, 16]].map(frond).join("")}</g><g fill="#1E4B2C">${[[-174, 20], [-122, 14], [-62, 14], [-4, 18], [26, 17]].map(frond).join("")}</g></g>
    <g fill="#E2553D">${dots([[63, 62.500, 2.700], [68.500, 63.500, 2.900], [66, 60, 2.400]])}</g>
    <path d="M-8 69C6 64 38 64 52 69" stroke="${NIGHT}" stroke-width="3" fill="none" stroke-linecap="round"/><path d="M7 73c2-8 11-10 15-10s13 2 15 10z" fill="#CC2B56"/><path d="M7 73h30" stroke="${CREAM}" stroke-width="2.200" stroke-linecap="round"/>
    <path d="M9 74h26v14H9z" fill="${CREAM}"/><path d="M9 74h8c0 6-2 10-8 11.500zM35 74h-8c0 6 2 10 8 11.500z" fill="#CC2B56"/><path d="M18 74h8v14h-8z" fill="${PLUM}"/><path d="M7 86.500h30v3.500H7z" fill="#C99A4E"/><path d="M10 90v2.500M34 90v2.500" stroke="#C99A4E" stroke-width="2.600" stroke-linecap="round"/>
    <path d="M51 93c1-6-2-10-1-15" stroke="${CREAM}" stroke-width="2" fill="none" stroke-linecap="round"/><g fill="${CREAM}">${[[50.500, 90, 8, -4], [50.500, 86.500, -8, -5], [50, 83, 7.500, -4.500], [50, 79.500, -5, -6]].map(thorn).join("")}</g>`;
};

/** The train comes: it is new, and he finds a grand old word for it. */
const engine = () => `<path d="M-20 91h124v43H-20z" fill="#2B1033"/><g transform="translate(4.200 7.500) scale(.86)"><g fill="${CREAM}">${dots([[57, 50, 5], [66, 48, 7.500], [76, 52, 8], [87, 48, 8.500]])}</g>
  <path d="M20 89 12 99M64 89l8 10" stroke="#C99A4E" stroke-width="2.600"/><path d="M37 44h10l2 12H35z" fill="${NIGHT}"/><path d="M34 42h16v4H34z" fill="${SUN}"/><path d="M18 60h48v24H18z" fill="${PLUM}"/><circle cx="42" cy="70" r="18" fill="${NIGHT}"/><circle cx="42" cy="70" r="14" fill="${PLUM}"/><circle cx="42" cy="70" r="14" fill="none" stroke="${SUN}" stroke-width="1.800"/>
  <circle cx="42" cy="66" r="6.500" fill="${SUN}"/><circle cx="42" cy="66" r="3.300" fill="${CREAM}"/><g fill="${SUN}">${dots([[31.500, 74], [36, 80], [48, 80], [52.500, 74]], 1.4)}</g><path d="M14 83h56v6H14z" fill="#CC2B56"/><g fill="#C99A4E">${dots([[22, 86], [62, 86]], 4)}</g><path d="M28 89h28l6 8H22z" fill="#8E1B3C"/><path d="M34 89l-3 8M42 89v8M50 89l3 8" stroke="${NIGHT}" stroke-width="1.600"/></g>`;

export const INDIA = {
  hungry_stones: { ground: "#6449AE", drawn: palace() },
  koti_chennaya: { ground: "#5F7D2A", drawn: palanquin() },
  gitanjali: { ground: "#17777C", drawn: boat() },
  godaan: { ground: "#F2A51F", ink: NIGHT, drawn: cow() },
  panchatantra: { ground: "#FFC94D", ink: NIGHT, drawn: riders() },
  thirukkural: { ground: "#7D1F45", drawn: leaves() },
  kanyasulkam: { ground: "#E2553D", drawn: stage() },
  saraswatichandra: { ground: "#2C357C", drawn: lily() },
  indulekha: { ground: "#1E6B4A", drawn: reads() },
  chha_mana: { ground: "#8FD6D0", ink: NIGHT, drawn: fields() },
  basavanna: { ground: "#F4DCAE", ink: NIGHT, drawn: rivers() },
  devdas: { ground: "#2A75AD", drawn: pot() },
  experiments_with_truth: { ground: "#F1E8D4", ink: NIGHT, drawn: wheel() },
  mansarovar: { ground: "#D3478F", drawn: fair() },
  shakuntala: { ground: "#B3C944", ink: NIGHT, drawn: fawn() },
  bhadrambhadra: { ground: "#A94F22", drawn: engine() },
  kabuliwala: { ground: "#F6B98F", ink: NIGHT, drawn: pedlar() },
};

// ---- what the moon of a part shows once she has come to its end (`../back/drawings.js`), on a square of 120 whose moon is a circle of 56 round its middle; the colours are names of bench.css
/** The palace at the foot of its hill, high over its stair and the river. */
const step = (i) => { const y = 66 + 40 * (i / 8) ** 1.35, w = 11 + (y - 62) * 0.587; return `<rect x="${(60 - w).toFixed(1)}" y="${y.toFixed(1)}" width="${(2 * w).toFixed(1)}" height="${(1.3 + i * 0.22).toFixed(1)}"/>`; };
const WHITE_PALACE = `<path d="M0 40c10-10 22-12 33-7 7-12 16-20 27-20s20 8 27 20c11-5 23-3 33 7v80H0z" fill="var(--fig)" opacity=".55"/><path d="M0 72c14-9 30-8 46-6h28c16-2 32-3 46 6v48H0z" fill="var(--bark)"/>
  <g fill="var(--glow)"><path d="M49 62h22l27 46H22z"/><rect x="30" y="48" width="60" height="14"/><rect x="49" y="41" width="22" height="21"/><rect x="27" y="43" width="6" height="19"/><rect x="87" y="43" width="6" height="19"/><rect x="24" y="61" width="72" height="3" rx="1"/>
  <path d="M51 41c-4-7 3-12 9-17 6 5 13 10 9 17zM27 43c-2-4 1-6 3-9 2 3 5 5 3 9zM87 43c-2-4 1-6 3-9 2 3 5 5 3 9z"/></g>
  <g fill="var(--tree)"><path d="M55 62V52c0-3 3-4 5-6 2 2 5 3 5 6v10z"/>${[37, 44, 76, 83].map((x) => `<path d="M${x - 2} 61v-6c0-2 1-2 2-3.500 1 1.500 2 1.500 2 3.500v6z"/>`).join("")}${[0, 1, 2, 3, 4, 5, 6, 7].map(step).join("")}</g>
  <path d="M0 106c12-4 20 3 32 0s20-3 32 0 20 3 32 0 16-2 24 0v14H0z" fill="var(--ground)"/>`;
/** By the book, and by the number of the part. */
export const MOONS = { hungry_stones: { 1: WHITE_PALACE } };
