// The parts of the picture that is sent. A canvas knows nothing of the page's style: `inLight` writes the light look's colours into a drawing, and its width and height. Then:
// `new Image()`, src = `asImage(...)`, `await decode()`. Made from numbers and fixed words only.

import { coverart, dots, reader, svg } from "../alone/parts.js";
import { art } from "../shelf/covers.js";

/** The light look, as bench.css has it. It is always light on the picture: it goes to somebody else. */
export const LIGHT = {
  tree: "#45184f", "tree-far": "#6c2f7c", "on-tree": "#fff8ec", fig: "#ff7f94", bark: "#6c2f7c", grain: "#45184f", ground: "#17777c", rose: "#f9a8b8", lagoon: "#8fd6d0",
  sunny: "#ffc94d", lamp: "#ffc94d", sun: "#ffc94d", halo: "#fff8ec", glow: "#fff8ec", cord: "#45184f", leaf: "#ffffff", "leaf-edge": "#dcc59c", "leaf-ink": "#2b1033", cover: "#cc2b56", "on-cover": "#fff8ec",
  you: "#f2a51f", "you-low": "#d98a10", skin: "#b9774a", hair: "#2b1033", ink: "#2b1033", paper: "#fff8ec",
};
/** What a class of bench.css says, for the few drawings that go by classes. */
const CLASSES = {
  near: "tree", far: "tree-far", figs: "fig", sun: "sun", ground: "ground", bark: "bark",
  grain: { fill: "none", stroke: "grain", "stroke-width": 3, "stroke-linecap": "round", opacity: 0.55 },
};
const asAttributes = (name) => {
  const own = CLASSES[name];
  if (!own) return "";
  return typeof own === "string" ? `fill="${LIGHT[own]}"` : Object.entries(own).map(([key, value]) => `${key}="${LIGHT[value] ?? value}"`).join(" ");
};
export const inLight = (drawing, wide, high) => drawing.replace("<svg ", `<svg xmlns="http://www.w3.org/2000/svg" width="${wide}" height="${high}" `)
  .replace(/var\(--([\w-]+)\)/g, (all, name) => LIGHT[name] ?? all).replace(/class="([\w-]*)"/g, (all, name) => asAttributes(name));
export const asImage = (drawing) => `data:image/svg+xml,${encodeURIComponent(drawing)}`;

/** The boy on his way round the tree: his head is at 0 0. */
const WALKING = `<path d="M-6 64l-9 18M8 62l10 18" stroke="#A5673D" stroke-width="6.500" stroke-linecap="round"/><path d="M-17 64C-19 36-14 22 0 20 16 22 20 40 18 64z" fill="#FFF8EC"/>
  <path d="M-14 34c-8 6-12 12-14 20M15 34c8 3 14 2 20-4" stroke="#A5673D" stroke-width="6" stroke-linecap="round" fill="none"/><circle r="19" fill="#A5673D"/>
  <path d="M-20 1C-21-16-10-23 1-22 14-22 21-13 20 1 12-1 5-6 1-11-4-5-12 0-20 1z" fill="#2B1033"/><path d="M6-21c4-6 9-7 12-5" stroke="#2B1033" stroke-width="3" fill="none" stroke-linecap="round"/>
  <g fill="#2B1033"><circle cx="2" cy="3" r="2.200"/><circle cx="13" cy="3" r="2.200"/></g><path d="M1 10q6 7 12 0z" fill="#FFF8EC" stroke="#2B1033" stroke-width="1.800" stroke-linejoin="round"/><circle cx="-4" cy="9" r="4" fill="#E0456B" opacity=".5"/>`;
/** The whole ground of the picture, 2 to 3: the field, the sun, the trunk, the hill, and the boy as long as the figures have room; he is of the first book, and stands under no other. */
export const backdrop = ({ boy = true } = {}) => svg("0 -309 346 519", `<rect y="-309" width="346" height="519" fill="var(--rose)"/><circle class="sun" cx="82" cy="112" r="78"/>
  <path class="bark" d="M212-600c6 300 8 620-18 814h128c-28-170-34-510-20-814z"/><path class="grain" d="M232-400c3 220 3 400-6 590M254-400c2 200 0 400 5 580M280-400c-2 200 0 380 12 540"/>
  <path class="ground" d="M0 150c90-22 256-22 346 0v64H0z"/>${boy ? `<g transform="translate(303 66) scale(.92)">${WALKING}</g>` : ""}`);
/** The tree over it: the dark crown, and its edge. As wide as the picture, a third as high. */
export const canopy = () => svg("0 0 390 130", `<g class="far">${dots([[30, 96, 24], [92, 100, 25], [150, 97, 22], [208, 101, 25], [266, 99, 23], [324, 101, 25], [378, 98, 23]])}</g><g class="figs">${dots([[34, 108], [100, 112], [204, 114], [330, 112]], 4)}</g>
  <g class="near"><rect width="390" height="90"/>${dots([[6, 86, 26], [60, 90, 28], [118, 86, 27], [176, 92, 28], [236, 88, 29], [294, 91, 27], [352, 87, 28], [396, 90, 22]])}</g>`);
/** The night is over: she holds the closed book to her. `book`: another one than the first, by its `id`. */
export const holding = (book = null) => svg("0 0 120 138", `<svg width="120" height="138" viewBox="0 0 120 138">${reader("closed", "nohands")}</svg>
  <g transform="translate(37 76) rotate(-3 24 60)"><rect x="1" y="1.500" width="50" height="62" rx="2" fill="var(--leaf-edge)"/><svg width="48" height="64" viewBox="0 0 84 112"><rect width="84" height="112" rx="5" fill="var(--cover)"/>${book ? art(book) : coverart()}<rect width="6" height="112" fill="#2B1033" opacity=".2"/></svg></g>
  <g fill="var(--skin)">${[0, 1, 2, 3].map((i) => `<rect x="${i % 3 ? 29 : 31}" y="${100 + i * 6.5}" width="${i % 3 ? 17 : 14}" height="6" rx="3"/><rect x="${i % 3 ? 78 : 79}" y="${97 + i * 6.5}" width="${i % 3 ? 17 : 14}" height="6" rx="3"/>`).join("")}</g>`, "person");
/** Another book than the first, standing: its boards without a word, for the letters of a page do not come into a drawing of its own, and its pages at the side. */
export const standing = (book) => svg("0 0 92 116", `<path d="M6 2h80a4 4 0 0 1 4 4v104a4 4 0 0 1-4 4H6z" fill="var(--leaf-edge)"/><path d="M87 5v106" stroke="var(--leaf)" stroke-width="1.500"/>
  <svg width="84" height="114" viewBox="0 0 84 114"><clipPath id="boards"><rect width="84" height="114" rx="4"/></clipPath><g clip-path="url(#boards)">${art(book)}<rect width="6" height="114" fill="#2B1033" opacity=".2"/></g></svg>`);
