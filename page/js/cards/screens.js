// The screens of a card: its question, by the end of the night or on a later day, and its other side.

import { button, crown, field, foot, frame, isDark, pair, seeking } from "../alone/screens/frame.js";
import { levelOf } from "../alone/fits.js";
import { draw } from "../alone/parts.js";
import { html } from "../html.js";
import { canSendCard } from "../kept/sheet.js";
import { nightName } from "../night.js";
import { another, small } from "../shelf/covers.js";
import { scene } from "./drawings.js";
import { places } from "./foot.js";
import { away, done, noneYet, notToday } from "./resting.js";

const FEW_DAYS = 7;
/** Letters from which a card of what she asked is set smaller, and smaller still, on its two sides. A Kannada letter is often two or three of them. */
const LONG = { en: { front: [70, 150], back: [260, 450] }, kn: { front: [60, 130], back: [230, 400] }, hi: { front: [60, 130], back: [230, 400] } };
const SIZES = ["", "long", "long corner", "longest corner"]; // in the end the picture gives way too, into the corner
const OF_THE_NIGHT = ["", "tight"]; // there the words are never so many (`book/cards.py`, LONGEST)

/** `who` draws whoever's page it is. */
export const screen = (cards, say, app, who) => pick(cards)(cards, say, app, who);

function pick(cards) {
  if (!cards.told) return away;
  if (!cards.told.finished) return noneYet;
  if (cards.rests) return notToday;
  if (!cards.card) return done;
  if (cards.turned) return back;
  return cards.evening ? tonight : laterDay;
}

/** The roots are the voice here too: they come down while a card is read, and hang still in the quiet seconds. */
const kind = (cards) => (cards.isReading ? "sunny cards saying" : "sunny cards");
const voice = (cards) => ({ voice: "wide", still: !cards.sound.isHeard });

/** A side without a sound has no press for it. The other side of a card of the book can be sent, where this phone has a way to. */
const top = (cards, say, side, out) => html`${button({ press: out, sign: "back", label: say("label.back"), kind: "round" })}${
  cards.address(cards.card, side) && html`<div class="choice" data-key="say">${toggle(cards, say.cards("read_it"))}</div>`}${
  side === "back" && canSendCard(cards.card) && html`<div class="choice sends" data-key="sends">${button({ press: "send_card", sign: "give", word: say.cards("send") })}</div>`}`;

const toggle = (cards, word, kind = "") => html`<button type="button" class="${kind}" data-press="say" aria-pressed="${String(cards.isReading)}">${draw("sign", "ear")}<span class="word-on">${word}</span></button>`;

/** What is wrong now, in one sentence, over the presses. */
function trouble(cards, say) {
  if (cards.isSearching || isDark({ server: cards.line })) return seeking(say);
  const { card, told, noSound } = cards;
  const words = card.from === "own" && !told.aloud ? "aloud_over" : noSound && "no_sound";
  return words && html`<p class="note" role="status" data-key="note">${say.cards(words)}</p>`;
}

/** The cards behind this one: their edges show that something follows. Two at most, so that nobody counts. */
const behind = (cards) => ["", "behind-1", "behind-2"][Math.min(2, cards.coming.length - 1)];

function when({ days, weekday }, say) {
  if (days <= 1) return say.cards("asked.yesterday");
  if (days < FEW_DAYS) return say.cards("asked.on")[weekday];
  const weeks = Math.floor(days / FEW_DAYS);
  return weeks === 1 ? say.cards("asked.last_week") : say.cards("asked.weeks_ago", { n: weeks });
}

/** So much smaller are the letters, by what has had room on this phone (`../alone/fits.js`), and on a card of hers by how many there are. */
function size(card, side, language) {
  const words = side === "front" ? card.question : `${card.title} ${card.points?.join(" ")} ${card.answer} ${card.quote}`;
  const key = `card ${side} ${language} ${innerWidth} ${innerHeight} ${words}`;
  const level = levelOf(key);
  if (card.from !== "own") return { key, size: OF_THE_NIGHT[Math.min(1, level)] };
  const [long, longest] = LONG[language]?.[side] ?? LONG.en[side];
  const many = side === "front" ? words.length : card.question.length + card.answer.length + (card.quote ?? "").length;
  return { key, size: SIZES[Math.min(3, Math.max(many > longest ? 3 : Number(many > long), level))] };
}

/** One card in the tree. What she asked may be of any length: then the words scroll in it, and it stays where it is. */
function hung(cards, side, inside) {
  const { card, quiet } = cards;
  const lit = side === "back";
  const own = card.from === "own";
  const fits = size(card, side, document.documentElement.lang);
  const words = html`${scene(own ? "bird" : card.drawing, lit, card.book)}<div class="text" data-key="text">${inside}</div>`;
  return html`<section class="field" data-key="field" data-fits="${fits.key}"><article class="keep ${behind(cards)} ${lit && "turned"} ${quiet && "quiet-now"} ${
    fits.size}" data-key="${card.number} ${side}">${own ? html`<div class="runs" tabindex="0" data-key="runs">${words}</div>` : words}</article></section>`;
}

const question = (cards, say) => hung(cards, "front", html`${
  cards.card.from === "own" && html`<p class="yours" data-key="when">${when(cards.card.asked, say)}</p>`}<h1 data-key="question">${cards.card.question}</h1>`);

/** An open evening gave them, and it read her the end of that night alone: so nothing says that she reached it, and it is said that not everything on them has been heard. An evening has the first book. */
const gaveAnEvening = ({ told, card }) => told.evening && !another(card.book);
const ofTheEvening = ({ card, coming }, say) => html`<b>${say.cards("of_the_evening", { night: nightName(say, card.night) })[coming.length - 1]}</b>&#32;${say.cards("not_heard_yet")}`;

/** Whose night it was: that of the open book is said as everywhere, that of another one with its book's name, and without that name nothing, or it would be taken for the open one's. */
function reached(cards, say) {
  const { card } = cards, night = nightName(say, card.night);
  if (another(card.book) === cards.book()) return say.cards("finished_night", { night });
  const book = cards.nameOf(card.book);
  return book && say.cards("finished_of", { night, book });
}

/** A card at the end of the night. */
function tonight(cards, say) {
  const { coming, isFirst } = cards;
  const whose = isFirst && !gaveAnEvening(cards) && reached(cards, say);
  const about = isFirst && gaveAnEvening(cards) ? ofTheEvening(cards, say) : isFirst
    ? html`${whose && html`<b>${whose}</b>&#32;`}${say.cards("so_that_it_stays")[coming.length - 1]}`
    : html`<b>${say.cards(cards.isLast ? "the_last" : "the_next")}</b>`;
  return frame({
    kind: kind(cards),
    crown: crown({ ...voice(cards), row: top(cards, say, "front", "back_to_it") }),
    field: question(cards, say),
    wall: html`${trouble(cards, say) || html`<p class="about" data-key="about">${about}</p>`}${foot(button({ press: "show", word: say.cards("show_it"), kind: "main" }))}`,
  });
}

const READ = { 1: "read_it", 2: "read_both" };

/** A card on a later day, or one of several that have come. */
function laterDay(cards, say) {
  const { isFirst, quiet, many } = cards;
  const head = isFirst ? say.cards("came_back")[many - 1] : say.cards(cards.isLast ? "the_last" : "the_next");
  const under = quiet ? say.cards("take_your_time") : isFirst && say.cards("takes_a_minute");
  const notNow = button({ press: "not_today", word: say.cards("not_today"), kind: "quiet" });
  const read = cards.address(cards.card, "front") && toggle(cards, say.cards(READ[Math.max(1, cards.aloud.length)] ?? "read_them"), "plain say");
  return frame({
    kind: kind(cards),
    crown: crown({ ...voice(cards), more: html`<div class="promise-box" data-key="head"><h1>${head}</h1>${under && html`<p>${under}</p>`}</div>` }),
    field: question(cards, say),
    wall: html`${trouble(cards, say)}${foot(read ? pair(read, notNow) : notNow, button({ press: "show", word: say.cards("show_it"), kind: "main" }))}`,
    tabs: places(cards, say, "cards"),
  });
}

/** The book's own sentence, on a leaf with its cover. `alone`: it is the whole answer. */
const quoted = ({ quote, book }, say, alone = false) => quote && html`<blockquote class="book ${alone ? "alone" : "rests"}" aria-label="${say("from_the_book")}" data-key="quote">${
  small(book)}<div class="leaf"><p>${quote}</p></div></blockquote>`;

const ofTheNight = ({ title, points, quote, book }, say) => html`<h1 tabindex="-1" data-head data-key="title">${title}</h1><ul class="three" data-key="points">${
  points.map((point) => html`<li>${point}</li>`)}</ul>${quoted({ quote, book }, say)}`;

const ofHers = ({ question: asked, answer, quote, book }, say) => html`<p class="asked-this" tabindex="-1" data-head data-key="asked">${asked}</p>${
  answer && html`<p class="answer" data-key="answer">${answer}</p>`}${quoted({ quote, book }, say, !answer)}`;

/** The other side. The two halves of one main press are the same size and colour: neither is the better answer. */
function back(cards, say) {
  const { card } = cards;
  const days = say.cards("back_in");
  const half = (press, word, under) => html`<button type="button" data-press="${press}"><b>${word}</b><span>${under}</span></button>`;
  return frame({
    kind: kind(cards),
    crown: crown({ ...voice(cards), row: top(cards, say, "back", "front") }),
    field: hung(cards, "back", card.from === "own" ? ofHers(card, say) : ofTheNight(card, say)),
    wall: html`${trouble(cards, say)}<nav class="even" data-key="even">${half("forgot", say.cards("forgot"), days[1])}${
      half("remembered", say.cards("remembered"), days[card.back_in])}</nav>`,
  });
}
