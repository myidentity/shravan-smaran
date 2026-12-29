// The way to the help: a site of its own that says how the app is used, for whoever is new or lost. Where the server was told of none (`data-help` in the page's first tag) there is no way to one, and no screen knows of it.
// It stands on every screen on which the app rests, in one place: the last at the foot, with its word, or where no foot stands beside the arrow back or the app's name. Which part of the help speaks of a screen each page says for itself, beside
// its list of screens (`helpedBy` in the three `view.js`): the names are the site's own.

import { draw } from "./alone/parts.js";
import { html } from "./html.js";

const SITE = document.documentElement.dataset.help ?? "";
const OPEN = ["open", "asking"]; // a microphone that hears, or that the phone is being asked for

/** In English the help is at the address itself, in every other language in a folder of it. */
const addressOf = (part, code) => `${SITE}${code === "en" ? "" : `${code}/`}#${part}`;

/** Whether one of these microphones is open: then no way leads away. */
export const hears = (...mics) => mics.some(({ state }) => OPEN.includes(state));

/** Puts the way onto a screen that is about to be drawn. `part`: of the help, or null where none may stand. It opens a page of its own: this one stays as it is, and so does her place. */
export function leadsToHelp(screen, part, code, words) {
  const foot = screen.querySelector(".tabs"), beside = screen.querySelector(".crown > .row > :is(.round, .name)"); // neither stands there while somebody types a name
  if (!SITE || !part || !(foot ?? beside)) return;
  const made = document.createElement("template");
  made.innerHTML = html`<a class="to-help" data-key="help" href="${addressOf(part, code)}" target="_blank" rel="noopener" aria-label="${words("help.label")}">${
    foot ? html`<span class="bulb">${draw("sign", "help")}</span><span class="word-on">${words("help.word")}</span>` : draw("sign", "help")}</a>`.text;
  if (foot) foot.append(made.content);
  else beside.after(made.content);
}

/** Where the book is being read aloud the way stops it first, as the press beside it does: nobody hears it while they read something else. So it does with the microphone of the shelf, as the arrow does. */
export const stopsForHelp = (app, press) => app.addEventListener("click", ({ target }) => {
  const stop = target.closest("a.to-help") && app.querySelector('button[data-press="pause"], main:has(.is-heard) button[data-press="whole_shelf"]');
  if (stop) press(stop);
});
