// The covers of the shelf, drawn like the cover of "Shyam's Mother" (`../alone/parts.js`, coverart): one thing that one sees in the book, flat and large, on a ground of its own.
// They look like one publisher's row: the title at the top on the left, the thing under it, and at the foot a dark ground on which the writer stands.
// Made from numbers and fixed words, but for a title and a writer, which come from outside and are escaped.

import { coverart, draw, svg } from "../alone/parts.js";
import { html } from "../html.js";
import { ENGLAND } from "./covers_england.js";
import { INDIA } from "./covers_india.js";

const FIRST = "shyamchi_aai"; // the book that the app began with: its words and its cover are the page's own
/** The `id` of a book, or null for that one. */
export const another = (id) => (id && id !== FIRST ? id : null);

/** `ground`: the colour of the boards; `ink`: of the title on it, cream where none is named; `drawn`: the thing, on 84 by 112, its foot from about 95 down as dark as cream letters need. */
const COVERS = { shyamchi_aai: { ground: "#CC2B56", drawn: coverart() }, ...INDIA, ...ENGLAND };
const STANDING = { shyamchi_aai: coverart([63, 20]) }; // with its title over it the sun stands lower

export const has = (id) => Object.hasOwn(COVERS, id);

const boards = (id, drawn) => `<rect x="-60" y="-60" width="204" height="232" fill="${COVERS[id].ground}"/>${drawn}`;
const NEARER = "translate(-4.200 -20) scale(1.100)"; // where no title stands over it the thing is larger, and in the middle
/** The inside of a cover of 84 by 112, without a word on it; null for a book that has none. */
export const art = (id) => (has(id) ? boards(id, id in STANDING ? COVERS[id].drawn : `<g transform="${NEARER}">${COVERS[id].drawn}</g>`) : null);

/** The cover as it stands small beside a sentence of its book, without a word on it. */
export const small = (id) => (another(id) && has(id) ? html([svg("0 0 84 112", art(id), "cover", 'preserveAspectRatio="xMidYMax slice"')]) : draw("cover"));

// ---- the words on a cover: as large as they have room for

const ROOM = 95; // from the left edge of the title to where the boards end, on a book of 128 by 168
const LEFT = 16;
/** The widest letters that a title of one row, two and three may have, and how far apart its rows stand. */
const TITLE = { en: { most: [22, 19, 15.5], apart: 1.12 }, kn: { most: [20, 18, 14.5], apart: 1.3 }, hi: { most: [20, 18, 14.5], apart: 1.3 } };
const WRITER = { en: { most: [15.5, 14], apart: 1.06 }, kn: { most: [14.5, 13], apart: 1.24 }, hi: { most: [14.5, 13], apart: 1.24 } };
/** A name that would have to be very small on one row stands on two, cut where its two halves meet. */
const HALVES = { Bhadrambhadra: ["Bhadram", "bhadra"], Kanyasulkam: ["Kanya", "sulkam"], Panchatantra: ["Pancha", "tantra"], Saraswatichandra: ["Saraswati", "chandra"], कन्याशुल्कम्: ["कन्या", "शुल्कम्"], सरस्वतीचंद्र: ["सरस्वती", "चंद्र"], भद्रंभद्र: ["भद्रं", "भद्र"] };

// How wide a letter is, in hundredths of its size: Young Serif, Noto Serif Kannada and Noto Serif Devanagari, the wider of the two pairs of letters in which a title and a writer are set. So a cover is drawn
// at once and stays as it is, also while the letters are still on their way.
const pairs = (text) => Object.fromEntries(text.split(" ").map((one) => [one[0], Number(one.slice(1))]));
const WIDE = {
  ...pairs("a62 b61 c51 d62 e52 f40 g53 h68 i35 j30 k63 l35 m104 n68 o57 p63 q63 r53 s54 t41 u66 v60 w93 x60 y58 z54 '22 ’32 .31 ,32 -40"),
  ...pairs("A79 B72 C75 D79 E76 F69 G77 H90 I41 J53 K80 L70 M104 N89 O82 P70 Q82 R80 S72 T79 U81 V78 W121 X85 Y79 Z75"),
  ...pairs("ಅ88 ಆ87 ಇ75 ಈ93 ಉ125 ಊ162 ಎ79 ಏ79 ಐ81 ಒ79 ಓ79 ಔ87 ಕ61 ಖ84 ಗ65 ಘ92 ಙ79 ಚ82 ಛ82 ಜ79 ಝ132 ಞ99 ಟ79 ಠ67 ಡ78 ಢ78 ಣ86 ತ62 ಥ78 ದ78 ಧ78 ನ74 ಪ80 ಫ80 ಬ81 ಭ81 ಮ113 ಯ129 ರ66 ಲ76 ವ80 ಶ68 ಷ81 ಸ74 ಹ82 ಳ72"),
  ...pairs("क74 ख76 ग56 घ58 ङ59 च62 छ65 ज70 झ73 ञ71 ट48 ठ54 ड54 ढ53 ण74 त57 थ63 द50 ध61 न55 प54 फ77 ब53 भ69 म59 य60 र41 ल71 व52 श69 ष55 स69 ह50 ळ74 अ73 आ100 इ49 ई49 उ51 ऊ71 ऋ86 ए56 ऐ56 ओ100 औ100 ा27 ि27 ी27 ु0 ू0 ृ0 े0 ै0 ो27 ौ27 ं0 ँ0 ः27 ़0"),
  ...pairs("ಾ45 ಿ2 ೀ45 ು35 ೂ71 ೃ11 ೆ2 ೇ45 ೈ10 ೊ71 ೋ116 ೌ45 ಂ60 ್35 \u200c0 \u200d0"),
};
const WORTH = 1.08; // so much larger do the letters have to become for one row more
const SPACE = 25, UNKNOWN = 90, UNDER = 11, AFTER_R = 58; // hundredths: a letter that hangs under the one before it, and one with the sign of an R behind it
const wide = (row) => [...row].reduce((sum, letter, k, all) => {
  if (letter === " ") return sum + SPACE;
  if (letter === "್" && !" \u200c".includes(all[k + 1] ?? " ")) return sum; // it only joins the two
  if (letter === "्") return sum - cutOff(all[k - 1], all[k + 1]);
  if (letter === "र" && all[k - 1] === "्") return sum; // it hangs under the one before it
  return sum + (all[k - 1] !== "್" ? WIDE[letter] ?? UNKNOWN : all[k - 2] === "ರ" ? AFTER_R : UNDER);
}, 0) / 100;

/** Hindi writes what is joined side by side: of the first letter its stem is left out, and an R stands over the next one. */
function cutOff(before, after = " ") {
  if (after === " " || after === "र") return 0;
  return WIDE[before] * (before === "र" ? 1 : 0.38);
}

/** Every way to set these words on so many rows. */
function ways(words, rows) {
  if (rows === 1) return [[words.join(" ")]];
  return words.slice(0, words.length - rows + 1).flatMap((_, k) => ways(words.slice(k + 1), rows - 1).map((rest) => [words.slice(0, k + 1).join(" "), ...rest]));
}

/** The rows in which these words are largest, and how large. */
export function set(text, { most }) {
  const words = text.trim().split(/\s+/).flatMap((word) => HALVES[word] ?? [word]);
  const all = most.slice(0, words.length).flatMap((top, k) => ways(words, k + 1).map((rows) => ({ rows, size: Math.min(top, ROOM / Math.max(...rows.map(wide))) })));
  const isCut = words.join("") === text.trim() && words.length > 1; // its halves never stand on one row with a gap between them
  return all.filter(({ rows }) => !isCut || rows.length > 1).reduce((best, one) => (one.size > best.size * (one.rows.length > best.rows.length ? WORTH : 1) ? one : best));
}

const row = (kind, y, size, ink, words) => html`<text class="${kind}" x="${LEFT}" y="${y.toFixed(1)}" style="font-size:${size.toFixed(1)}px;fill:${ink}">${words}</text>`;
const CREAM = "#FFF8EC", FOOT = 157;

let stood = 0; // so many books have been stood up on this page: each clips its boards by a name of its own

/** The whole book, standing: its cover with title and writer, and its pages at the side. `language` is that of the title. */
export function cover(id, { title, writer, language }) {
  if (!has(id)) return null;
  const own = `boards-${(stood += 1)}`, how = TITLE[language] ?? TITLE.en, by = WRITER[language] ?? WRITER.en;
  const name = set(title, how), from = set(writer, by), { ink = CREAM } = COVERS[id];
  const top = 8 + name.size * 0.95;
  const names = name.rows.map((words, k) => row("title", top + k * name.size * how.apart, name.size, ink, words));
  const writers = from.rows.map((words, k) => row("author", FOOT - (from.rows.length - 1 - k) * from.size * by.apart, from.size, CREAM, words));
  return html`<svg class="stood" viewBox="0 0 128 168" aria-hidden="true">${html([`<path d="M8 4h114a4 4 0 0 1 4 4v152a4 4 0 0 1-4 4H8z" fill="var(--leaf-edge)"/><path d="M122.500 8v152M119.500 8v152" stroke="var(--leaf)" stroke-width="1.500"/>
    <clipPath id="${own}"><rect width="118" height="164" rx="5"/></clipPath><g clip-path="url(#${own})"><g transform="translate(-1 -6) scale(1.430)">${boards(id, STANDING[id] ?? COVERS[id].drawn)}</g><rect width="9" height="164" fill="#2B1033" opacity=".2"/></g>`])}${names}${writers}</svg>`;
}

const drawn = new Map(); // each is drawn once: nothing on it changes
/** The same, kept: what stands on many drawings of one screen stays the same drawing. */
export function standing(id, { title, writer, language }) {
  const key = [id, title, writer, language].join("\n");
  if (!drawn.has(key)) drawn.set(key, cover(id, { title, writer, language }));
  return drawn.get(key);
}
