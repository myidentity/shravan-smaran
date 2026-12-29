// The picture of what she kept: 1080 x 1620, always in the light look. Every place, size, colour and font of it stands here, in the picture's own pixels. `plan` says how it
// stands, `paint` puts it onto a canvas; `file.js` makes a file of it.
// `images`: the drawings of drawings.js, each decoded: `ground` (backdrop), `plain` (backdrop without the boy), `canopy`, `her` (holding), and for another book than the first `cover` (standing).

import { inOneRow, rowsOf } from "./rows.js";

export const WIDE = 1080, HIGH = 1620;
const INK = "#2b1033", CREAM = "#fff8ec", CORD = "#45184f", SHADE = "rgb(43 16 51 / 0.18)";
const CARDS = [CREAM, "#ffc94d", "#8fd6d0"]; // the first, the second, the third
const TURNED = [-1.6, 1.4, -1]; // degrees
const SIDE = 56, MARGIN = 62, PADDING = 46, ABOVE = 26, BELOW = 32, BETWEEN = 8, ROUND = 36, NARROWEST = 440;
const WIDEST = [896, 896, 800]; // the third one is narrower: the boy is beside it
const CORDS = [81, -93, 0.5]; // where the cord goes up: from the card's left edge, from its right one, in its middle

/** [the headline, the book's sentence], the largest first. One card has the tree to itself, and is larger. */
const SIZES = {
  1: [[92, 62], [84, 58], [76, 54], [70, 50], [64, 46], [60, 43], [56, 41], [52, 38], [48, 36]],
  2: [[74, 52], [70, 49], [64, 46], [60, 43], [56, 41], [52, 38], [48, 36]],
  3: [[64, 46], [60, 44], [56, 41], [52, 38], [48, 36]],
};
const ROWS = { title: 2, quote: 4 }; // at the smallest size, not more
const LEAST = 10; // between two cards
/** Kannada and Hindi letters are larger to the eye at the same size, as on every screen: they begin one step lower. */
const largest = (language, many) => (language === "en" ? SIZES[many] : SIZES[many].slice(1));
/** Where the cards have room, from the tree's edge down: over the boy, beside him (the third card), or, when she and he have gone, down to the names. */
const TOP = 356, OVER_THE_BOY = 1084, BESIDE_THE_BOY = 1296, TO_THE_NAMES = 1466;

const HERS = { from: 56, to: 36, beside: 404, gap: 40 }; // her name: its letters, where it begins beside the woman with the book, and how far from the app's name it ends
const FEET = { en: { under: 204, app: [1514, 1580], name: 1580 }, kn: { under: 208, app: [1502, 1578], name: 1578 }, hi: { under: 208, app: [1502, 1578], name: 1578 } }; // on which the letters stand
const HEAD = { en: 86, kn: 76, hi: 76 };
/** Another book than the first stands in the tree's crown, beside the headline and its name: she who holds it gives way to long cards. */
export const COVER = { x: 900, y: 44, wide: 118, high: 149 };

/** The page's own letters. Each has those of the other languages behind it: a name may be written in any. */
const FONTS = {
  en: { head: '400 {}px "Young Serif", "Noto Serif Kannada", serif', book: '400 {}px "Tiro Kannada", serif', text: '400 {}px "Anek Latin", "Anek Kannada", sans-serif', rows: { title: 1.16, quote: 1.28 } },
  kn: { head: '700 {}px "Noto Serif Kannada", serif', book: '400 {}px "Tiro Kannada", serif', text: '400 {}px "Anek Kannada", "Anek Latin", sans-serif', rows: { title: 1.38, quote: 1.46 } },
  hi: {
    head: '700 {}px "Noto Serif Devanagari", "Noto Serif Kannada", serif', book: '400 {}px "Tiro Devanagari Hindi", "Tiro Kannada", serif', text: '400 {}px "Anek Devanagari", "Anek Latin", sans-serif',
    rows: { title: 1.38, quote: 1.46 },
  },
};
export const font = (language, kind, size) => FONTS[language][kind].replace("{}", size);

/** [a font, every word that will stand there in it]. A font comes in pieces, each only when its own letters are asked for. */
export const lettersOf = ({ cards, words, name, language }) => Object.entries({
  head: [words.head, ...words.app, name, ...cards.map(({ title }) => title)], book: cards.map(({ quote }) => quote), text: [words.under],
}).map(([kind, some]) => [font(language, kind, 48), `${some.join(" ")}…`]);

function measured({ title, quote }, k, [large, small], language, most, ctx) {
  const wide = WIDEST[k] - 2 * PADDING;
  const set = (kind, words, size, rows) => {
    ctx.font = font(language, kind, size);
    const widthOf = (some) => ctx.measureText(some).width;
    const all = rowsOf(words, wide, rows, widthOf);
    return { all, wide: Math.max(...all.map(widthOf)) };
  };
  const one = set("head", title, large, most.title), two = set("book", quote, small, most.quote);
  const { rows } = FONTS[language];
  return {
    title: one.all, quote: two.all, isTooWide: Math.max(one.wide, two.wide) > wide, wide: Math.max(NARROWEST, one.wide + 2 * PADDING, two.wide + 2 * PADDING),
    high: ABOVE + one.all.length * large * rows.title + BETWEEN + two.all.length * small * rows.quote + BELOW,
  };
}

/** How the cards stand: first she and the boy give way, then the letters, and at last the rows. */
export function plan({ cards, language }, ctx) {
  const many = cards.length;
  const room = [{ figures: true, to: many === 3 ? BESIDE_THE_BOY : OVER_THE_BOY }, { figures: false, to: TO_THE_NAMES }];
  const sizes = largest(language, many), smallest = sizes.at(-1), [first] = largest(language, 3);
  const fits = (all, to) => all.reduce((sum, { high }) => sum + high, 0) + LEAST * (many - 1) <= to - TOP;
  const tried = (size, most = { title: Infinity, quote: Infinity }) => cards.map((card, k) => measured(card, k, size, language, most, ctx));
  // one card and two come down to the letters of three before anybody has to go
  const tries = [...sizes.filter(([title]) => title >= first[0]).map((size) => [size, room[0]]), ...sizes.filter(([title]) => title <= first[0]).map((size) => [size, room[1]])];
  for (const [size, { figures, to }] of tries) {
    const all = tried(size);
    if (all.every(({ title, isTooWide }) => title.length <= ROWS.title && !isTooWide) && fits(all, to)) return { size, figures, to, all };
  }
  for (let quote = ROWS.quote; ; quote--) {
    const all = tried(smallest, { ...ROWS, quote });
    if (quote === 1 || fits(all, room[1].to)) return { size: smallest, figures: false, to: room[1].to, all };
  }
}

/** Where each card stands: the rest of the room is shared out between them, over the first and under the last. */
function placed({ size, to, all }, language) {
  const free = to - TOP - all.reduce((sum, { high }) => sum + high, 0);
  const gap = Math.min(free / (all.length + 1), 96);
  let y = TOP + (free - gap * (all.length - 1)) / 2;
  return all.map((card, k) => {
    const here = { ...card, k, x: k === 1 ? WIDE - SIDE - card.wide : SIDE, y, size, language };
    y += card.high + gap;
    return here;
  });
}

/** `roundRect` is not on every phone yet. */
function rounded(ctx, x, y, wide, high) {
  const right = x + wide, foot = y + high;
  ctx.beginPath();
  ctx.moveTo(x + ROUND, y);
  for (const [a, b, c, d] of [[right, y, right, foot], [right, foot, x, foot], [x, foot, x, y], [x, y, right, y]]) ctx.arcTo(a, b, c, d, ROUND);
  ctx.closePath();
  ctx.fill();
}

function aCard(ctx, { k, x, y, wide, high, title, quote, size: [large, small], language }) {
  const { rows } = FONTS[language];
  ctx.save();
  ctx.translate(x + wide / 2, y + high / 2);
  ctx.rotate((TURNED[k] * Math.PI) / 180);
  for (const [down, colour] of [[12, SHADE], [0, CARDS[k]]]) {
    ctx.fillStyle = colour;
    rounded(ctx, -wide / 2, -high / 2 + down, wide, high);
  }
  ctx.fillStyle = INK;
  let at = -high / 2 + ABOVE;
  for (const [kind, all, each, step] of [["head", title, large, rows.title], ["book", quote, small, rows.quote]]) {
    ctx.font = font(language, kind, each);
    for (const row of all) {
      ctx.fillText(row, -wide / 2 + PADDING, at + each * (step / 2 + 0.33)); // the letters' foot in a row of this height
      at += each * step;
    }
    at += BETWEEN;
  }
  ctx.restore();
}

function theCards(ctx, cards) {
  for (const card of [...cards].reverse()) { // each cord goes up behind the cards over it
    const cord = CORDS[card.k];
    ctx.fillStyle = CORD;
    ctx.fillRect(cord === 0.5 ? card.x + card.wide / 2 : cord < 0 ? card.x + card.wide + cord : card.x + cord, 200, 12, card.y + 30 - 200);
    aCard(ctx, card);
  }
}

/** The names on the hill: the app's on two lines, and hers, or none. A name that would take more than half of the place gets the whole of it, and the woman with the book goes. */
function theNames(ctx, { name, words, language }, figures, her) {
  const { app, name: foot } = FEET[language];
  ctx.font = font(language, "head", HERS.from);
  const appWide = Math.max(...words.app.map((one) => ctx.measureText(one).width));
  const ends = WIDE - MARGIN - appWide - HERS.gap;
  const isLong = ctx.measureText(name).width > Math.min((ends - MARGIN) / 2, ends - HERS.beside);
  if (figures && !isLong) ctx.drawImage(her, 44, 1259, 331, 381);
  ctx.textAlign = "right";
  words.app.forEach((one, k) => ctx.fillText(one, WIDE - MARGIN, app[k]));
  ctx.textAlign = "left";
  const from = figures && !isLong ? HERS.beside : MARGIN;
  if (name) ctx.fillText(inOneRow(ctx, (size) => font(language, "head", size), name, HERS, ends - from), from, foot);
}

/** `cards`: {title, quote} each; `name`: hers, or "" for none; `words`: {head, under, app: [one, two]}. `images` are those of its book. */
export function paint(ctx, what, images) {
  const { words, language } = what;
  const how = plan(what, ctx);
  ctx.textBaseline = "alphabetic";
  ctx.drawImage(how.figures ? images.ground : images.plain, 0, 0, WIDE, HIGH);
  theCards(ctx, placed(how, language));
  ctx.drawImage(images.canopy, 0, 0, WIDE, 360);
  ctx.fillStyle = CREAM;
  if (images.cover) ctx.drawImage(images.cover, COVER.x, COVER.y, COVER.wide, COVER.high);
  const wide = (images.cover ? COVER.x - 24 : WIDE - MARGIN) - MARGIN;
  ctx.fillText(inOneRow(ctx, (size) => font(language, "head", size), words.head, { from: HEAD[language], to: 60 }, wide), MARGIN, 128);
  ctx.fillText(inOneRow(ctx, (size) => font(language, "text", size), words.under, { from: 50, to: 40 }, wide), MARGIN, FEET[language].under);
  theNames(ctx, what, how.figures, images.her);
}
