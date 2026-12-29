// What every screen is put together from: the tree's edge at the top, a field, the wall at the foot with the presses on it.

import { html } from "../../html.js";
import { nightName } from "../../night.js";
import { standing } from "../../shelf/covers.js";
import { draw } from "../parts.js";

/** `field` is what stands between the tree and the wall; `kind` its colour; `tabs` the two places under the wall (`../../cards/foot.js`). */
export const frame = ({ kind = "", crown, field, wall, tabs = null }) =>
  html`<main class="phone ${kind}">${crown}${field}<section class="wall" data-key="wall">${wall}</section>${tabs}</main>`;

/** `voice`: how the roots hang ("wide", "side", "open", "thinking", or null), `still`: nobody speaks. */
export const crown = ({ voice = null, still = false, row, more = null }) =>
  html`<header class="crown" data-key="crown">${voice && draw("voice", voice, still)}${draw("edge")}<div class="row">${row}</div>${more}</header>`;

export const field = (inside, kind = "") => html`<section class="field ${kind}" data-key="field">${inside}</section>`;

/** `press` is what it does (presses.js); without a word it needs a `label`. `last`: the sign stands behind the word. `hidden`: it waits, unseen, and stays the same button. */
export function button({ press, value = null, sign = null, word = null, label = null, kind = "plain", lit = false, last = false, off = false, hidden = false }) {
  const drawn = sign && (lit ? html`<span class="lit">${draw("sign", sign)}</span>` : draw("sign", sign));
  const said = word && html`<span class="word-on">${word}</span>`;
  return html`<button type="button" class="${kind}" data-press="${press}" ${value && html`data-value="${value}"`} ${
    label && html`aria-label="${label}"`} ${off && html`aria-disabled="true"`} ${hidden && html`hidden`}>${last ? [said, drawn] : [drawn, said]}</button>`;
}

/** So many of the last words stay on one row. */
export function together(text, many) {
  const words = text.split(" ");
  return [...words.slice(0, -many), words.slice(-many).join("\u00a0")].join(" ");
}

export const foot = (...buttons) => html`<nav class="foot" data-key="foot">${buttons}</nav>`;
export const pair = (...buttons) => html`<div class="pair" data-key="pair">${buttons}</div>`;
export const back = (say, press) => button({ press, sign: "back", label: say("label.back"), kind: "round" });
/** To the picture of what she kept: where the night has a card, whether one waits today or not. */
export const shareKept = ({ cards }, say, kind = "plain") => cards.any.has && button({ press: "share_kept", sign: "give", word: say.back("share"), kind });
/** Where nothing more of the open book is here. */
export const toTheShelf = (say, kind = "main") => button({ press: "shelf", sign: "shelf", word: say.shelf("whole"), kind });
/** On with the book that is read to her. A sign that plays stands only on a press after which something is heard. */
export const andThen = (say, kind = "main") => button({ press: "go_on", sign: "play", word: say("and_then"), kind, last: true });
/** On with it for whoever reads by eye: the text opens. Also where it is not known in which way she reads, as on a club's page. */
export const readOn = (say, { press = "go_on", value = null, word = say.letters("read_on"), label = null, kind = "main" } = {}) => button({ press, value, sign: "book", word, label, kind });
/** The one or the other, by how she reads. */
export const goesOn = (reader, say, kind = "main") => (reader.way === "eye" ? readOn(say, { kind }) : andThen(say, kind));
/** Out of a question: the book plays on; by eye it leads back to her text, and from a question that was asked after the last line back to the end. */
export function outOfIt(reader, say, kind = "main") {
  if (reader.way === "eye") return readOn(say, { word: say("back_to_text"), kind });
  return reader.isAfterTheLastLine ? button({ press: "go_on", sign: "back", word: say("label.back"), kind }) : andThen(say, kind);
}

/** In a club only this reader sees it: a lock, and the words for whoever has the screen read out. Whoever reads alone has nobody to hide it from. */
export const lock = (reader, say) => reader.inClub && html`<span class="lock" role="img" aria-label="${say("just_you")}">${draw("sign", "lock")}</span>`;

/** The two ways into the book; the one she is in is pressed. */
export function ways(reader, say) {
  const way = (name, press, sign, word) =>
    html`<button type="button" data-press="${press}" aria-pressed="${String(reader.way === name)}" ${reader.way === name && html`aria-disabled="true"`}>${
      draw("sign", sign)}<span class="word-on">${word}</span></button>`;
  return html`<div class="choice" data-key="ways">${way("ear", "listen_on", "ear", say("listen"))}${way("eye", "read", "book", say("read"))}</div>`;
}

export const lean = (how, style, kind = "") => html`<div class="lean ${kind}" style="${style}" data-key="lean">${how}</div>`;
/** What the first book is called, on the two rows of its cover. */
export function onTwoRows(name) {
  const [one, ...two] = name.split(" ");
  return [one, two.join(" ")];
}

/** The open book, standing. `say.of`: the `id` of another one than the first. */
export const book = (say, app, style) => html`<div class="stands" style="${style}" role="img" aria-label="${say("label.cover")}" data-key="stands">${
  say.of ? standing(say.of, { title: say("book"), writer: say("writer"), language: document.documentElement.lang }) : draw("standing", ...onTwoRows(say("book")), say("writer"))}</div>`;

const at = ({ night, line }) => (night ? Math.round((100 * night.start(line ?? night.first)) / night.seconds) : 0);
export const share = (reader) => at(reader) / 100;
export const along = (reader, more = null) => html`<div class="along" style="--at:${at(reader)}%">${more}</div>`;

/** Rounded like the minutes of the whole part on the first screen, or the first line would have more left than there is. At the last
 * line nothing is left. */
export function minutesLeft({ night, line }, say) {
  if (!night || line === night.last) return "";
  const n = Math.max(1, Math.round((night.seconds - night.start(line ?? night.first)) / 60));
  return n === 1 ? say("minute_left") : say("minutes_left", { n });
}

/** There is no line, or the lines of the night do not come. */
export const isDark = (reader) => reader.server.isDark || Boolean(reader.isLate);
export const seeking = (say) => html`<span class="seeking" role="status" data-key="seeking">${draw("sign", "seeking")}<span>${say("searching")}</span></span>`;

/** A sentence of one part or of two, as one. */
export const whole = (say, key) => [say(key)].flat().join(" ");

/** Small beside the field in which she can type: that the phone gave no microphone, and how that is changed where the page knows it. `why`: as `../../mic.js` has it. */
export const noMic = (why, say) => html`<p class="no-mic" role="status" data-key="no-mic">${whole(say, `no_mic.${why}`)}</p>`;

/** What is wrong now, in one sentence, on every screen at the same place: above the presses. */
export function notice(reader, say, { dark = true, more = null } = {}) {
  const key = reader.notice ?? more ?? (reader.trouble ? "did_not_work" : dark && isDark(reader) ? "searching" : null);
  return html`<p class="notice" role="status" data-key="notice">${key && whole(say, key)}</p>`;
}

/** What the part is called that she has open: of the first book's Night One the page knows it, of any other the server tells it, in the language in which it told. */
export const partName = ({ open, language }, say) => (open?.called && open.language === language ? open.called : (open?.number ?? 1) === 1 ? say("part") : "");
/** And the night. */
export const nightOf = ({ open }, say) => nightName(say, open?.number);

/** Where she is: how far along, the part's name, the minutes left, or that the connection is being looked for. */
export const place = (reader, say) => html`<div class="progress" data-key="progress" role="img" aria-label="${say("label.so_far")}">${along(reader)}</div>
  <p class="meta" data-key="meta"><b>${partName(reader, say)}</b>${isDark(reader) ? seeking(say) : html`<span data-key="left">${minutesLeft(reader, say)}</span>`}</p>`;
