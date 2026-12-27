// The picture of what she kept, with the presses to send it; what she can change on it; and what stands there where nothing can be copied, or no card can be had.

import { draw } from "../alone/parts.js";
import { button, crown, field, foot, frame, lean, pair } from "../alone/screens/frame.js";
import { html } from "../html.js";
import { nightName } from "../night.js";
import { backdrop, canopy, holding } from "./drawings.js";
import { MOST } from "./model.js";

export const NAME_AT = "kept-name"; // the field with her name
const LOW = 520; // pixels: where the browser's window itself gets lower for the phone's keyboard, it is so low only then
const PLACES = ["--at:19%;--low:70px;--slow:3.4s", "--at:51%;--low:104px;--slow:2.9s", "--at:82%;--low:58px;--slow:3.8s"]; // of three cards that are not there

export const screen = ({ share }, say) => pick(share)(share, say);

function pick(share) {
  if (share.isAway) return away;
  if (share.holdsWords) return wordsToHold;
  return share.isChanging ? changing : thePicture;
}

const drawn = (drawing) => html([drawing]);
const arrow = (press, say) => button({ press, sign: "back", label: say("label.back"), kind: "round" });
const says = ({ notice }, say) => html`<p class="notice" role="status" data-key="notice">${notice && say.kept(notice)}</p>`;

// ---- the picture

/** The file itself. Until it is there its place is kept by what it will be painted on: the tree, she and the boy, and no card yet. */
const theFile = ({ picture, picked, hasFailed, book }, say) => html`<figure class="picture" data-key="picture">${
  picture ? html`<img src="${picture.url}" width="1080" height="1620" alt="${say.kept("label.picture", { titles: picked.map(({ title }) => title).join(", ") })}">`
    : html`<div class="being-made">${drawn(backdrop({ boy: !book }))}${drawn(canopy())}${drawn(holding(book))}${!hasFailed && html`<p role="status">${say.kept("making")}</p>`}</div>`}</figure>`;

/** Which presses stand there goes by what this phone can do (`sheet.js`). What is not there yet cannot be sent or kept, and an older one never is. */
function presses(share, say) {
  const { can, used, picture, told } = share;
  const off = !picture;
  const change = button({ press: "change_kept", sign: "pen", word: say.kept("change"), off: !told });
  const send = button({ press: "send_kept", sign: "give", word: say.kept(can === "file" ? "send" : "send_words"), kind: can === "file" ? "main" : "main longer", off: can === "file" ? off : !told });
  const keep = (kind) => button({ press: "keep_picture", word: say.kept("keep"), kind: kind === "main" ? "main longer" : kind, off });
  const copy = button({ press: "copy_words", sign: "copy", word: say.kept("copy"), off: !told });
  const toTheBook = button({ press: "to_the_book", sign: "book", word: say.cards("back_to_book"), kind: "quiet" });
  const under = { file: [used && toTheBook], words: [keep("plain"), used && toTheBook], none: [copy, toTheBook] }[can].filter(Boolean);
  return html`<nav class="send-row" data-key="send">${pair(change, can === "none" ? keep("main") : send)}${under.length > 0 && html`<div class="pair" data-key="under">${under}</div>`}</nav>`;
}

/** To the picture of another night, by its name. */
const ofAnother = (share, say) => share.others.map((number) => button({ press: "kept_of", value: number, word: nightName(say, number), kind: "quiet" }));

const thePicture = (share, say) => html`<main class="phone sending"><header class="top" data-key="top">${arrow("leave_kept", say)}${ofAnother(share, say)}</header>${theFile(share, say)}${says(share, say)}${presses(share, say)}</main>`;

/** Nothing can be copied here: the words stand there to be held. */
function wordsToHold(share, say) {
  const [sentence, address] = share.text.split("\n");
  return html`<main class="phone sending"><header class="top" data-key="top">${arrow("words_done", say)}</header>
    <section class="holds-words" data-key="words"><h1>${say.kept("hold_the_words")}</h1><p class="the-words" role="group" aria-label="${say.kept("label.words")}">${sentence}<span>${address}</span></p></section>
    <nav class="send-row" data-key="send">${button({ press: "words_done", word: say("done"), kind: "main" })}</nav></main>`;
}

/** The night's cards cannot be fetched. */
const away = (share, say) => frame({
  kind: "sunny no-cards",
  crown: crown({ row: arrow("leave_kept", say), more: html`<div class="promise-box" data-key="head"><h1>${say.kept("no_connection")}</h1></div>` }),
  field: field(html`${draw("view", "low", "bare")}<ul class="in-tree" aria-hidden="true" data-key="tree">${PLACES.map((at) => html`<li class="to-come" style="${at}"></li>`)}</ul>`),
  wall: html`${lean(draw("reader", "up", "chin"), "left:42px;--tilt:3deg;--wide:min(176px, 22dvh)")}${foot(button({ press: "ask_again", sign: "again", word: say.cards("try_again"), kind: "main" }))}`,
});

// ---- "Change it"

/** The keyboard is open (`../keyboard.js`): there is room for her name and "Done" alone. */
const isTyping = () => document.activeElement?.id === NAME_AT && (document.documentElement.style.getPropertyValue("--seen") !== "" || innerHeight < LOW);

const herName = ({ kept, name }, say) => html`<label class="signs" data-key="signs"><small>${say.kept("your_name")}</small><input id="${NAME_AT}" type="text" autocomplete="given-name" enterkeyhint="done" value="${kept.get("signed") ?? name}"></label>`;

const toChoose = ({ cards, chosen }, say) => html`<div class="to-choose ${cards.length > MOST && "many"}" role="group" aria-label="${say.kept("which")}" data-key="cards">${cards.map(({ number, title, quote }) =>
  html`<button type="button" data-press="choose_card" data-value="${number}" data-key="card ${number}" aria-pressed="${String(chosen.includes(number))}"><span class="its-words"><b>${title}</b><span>${quote}</span></span><i class="tick">${draw("sign", "done")}</i></button>`)}</div>`;

/** Which cards stand on it, and her name. Each press works at once: the arrow does what "Done" does. */
function changing(share, say) {
  const typing = isTyping();
  return frame({
    kind: typing ? "sunny changing typed" : "sunny changing",
    crown: crown({ row: html`${arrow("change_done", say)}${!typing && html`<h1 data-key="which">${say.kept("which")}</h1>`}` }),
    field: field(""),
    wall: html`${!typing && lean(drawn(holding(share.book)), "")}${!typing && toChoose(share, say)}${herName(share, say)}${says(share, say)}${foot(button({ press: "change_done", word: say("done"), kind: "main" }))}`,
  });
}
