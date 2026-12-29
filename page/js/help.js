// The way to the help: a site of its own that says how the app is used, for whoever is new or lost. Where the server was told of none (`data-help` in the page's first tag) there is no way to one, and no screen knows of it.
// It stands on every screen on which the app rests, in one place: the last at the foot, with its word, or where no foot stands beside the arrow back or the app's name. Which part of the help speaks of a screen each page says for itself, beside
// its list of screens (`helpedBy` in the three `view.js`): the names are the site's own.

import { draw } from "./alone/parts.js";
import { html } from "./html.js";

const SITE = document.documentElement.dataset.help ?? "";
const OPEN = ["open", "asking"]; // a microphone that hears, or that the phone is being asked for

/** What somebody may ask who is lost at this moment: {question: [the part of the help that answers it, behind what on the screen it stands]}. The words are in `help.asks`. */
const ASKS = {
  new_here: ["start", ".wall > :is(.foot, .with-others)"],
  what_milestone: ["milestone", ".of-rest, .of-the-rest"],
  why_not: ["ask", ".told > :is(.answer, .beside-it)"],
  how_allow: ["microphone", ".no-mic"],
  what_now: ["trouble", ".asks .answer, .told-you, .told-you ~ .choice"], // behind the press that tries again
  why_over: ["trouble", ".asks .answer, .told-you"],
  which_books: ["shelf", ".told-you, .of-whom"],
  what_cards: ["cards", ".promise-box > p"],
  which_way: ["club", ".promise-box > h1"],
  what_is_this: ["invited", ".friend-door:has(.who-are-you) .promise-box > h1"],
  no_club: ["invited", ".promise-box > p"],
  nobody: ["alone", ".promise-box > p"],
  nobody_came: ["alone", ".note"],
  take_back: ["letters", ".read-when"],
};

/** In English the help is at the address itself, in every other language in a folder of it. */
const addressOf = (part, code) => `${SITE}${code === "en" ? "" : `${code}/`}#${part}`;

/** Whether one of these microphones is open: then no way leads away. */
export const hears = (...mics) => mics.some(({ state }) => OPEN.includes(state));

const link = (part, code, inside, more) => html`<a ${more} href="${addressOf(part, code)}" target="_blank" rel="noopener">${inside}</a>`;
function made(markup) {
  const place = document.createElement("template");
  place.innerHTML = markup.text;
  return place.content;
}

/** Puts one question of whoever is lost onto the screen, as a quiet line that leads to its answer. `ask`: its name, or null. On a very low phone there is no room for most of them, and the way stands there all the same (help.css). */
function asks(screen, ask, code, words) {
  const [part, behind] = ASKS[ask] ?? [], place = ask && [...screen.querySelectorAll(behind)].at(-1);
  if (place) place.after(made(html`<p class="lost ${ask}" data-key="lost">${link(part, code, html`<u>${words(`help.asks.${ask}`)}</u>`, html`data-key="${ask}"`)}</p>`));
}

/** Puts the way onto a screen that is about to be drawn. `part`: of the help, or null where none may stand, and then no question either; `ask`: what is asked at this moment (`ASKS`), or null. It opens a page of its own: this one stays as it is, and so does her place. */
export function leadsToHelp(screen, { part, ask = null }, code, words) {
  const foot = screen.querySelector(".tabs"), beside = screen.querySelector(".crown > .row > :is(.round, .name)"); // neither stands there while somebody types a name
  if (!SITE || !part) return;
  asks(screen, ask, code, words);
  if (!(foot ?? beside)) return;
  const inside = foot ? html`<span class="bulb">${draw("sign", "help")}</span><span class="word-on">${words("help.word")}</span>` : draw("sign", "help");
  const way = made(link(part, code, inside, html`class="to-help" data-key="help" aria-label="${words("help.label")}"`));
  if (foot) foot.append(way);
  else beside.after(way);
}

/** Where the book is being read aloud the way stops it first, as the press beside it does: nobody hears it while they read something else. So it does with the microphone of the shelf, as the arrow does. */
export const stopsForHelp = (app, press) => app.addEventListener("click", ({ target }) => {
  const stop = target.closest("a") && app.querySelector('button[data-press="pause"], main:has(.is-heard) button[data-press="whole_shelf"]');
  if (stop) press(stop);
});
