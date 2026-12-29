// What stands over a screen for as long as somebody looks at it, and leads back to it: where a book comes from, over its first screen, its milestones (`milestones.js`), and a piece of its printed page, over the book that is read.
// Nothing of hers moves by either, and the server is told of neither.

import { html } from "../../html.js";
import { pictures } from "../../pictures.js";
import { draw } from "../parts.js";
import { book, button, crown, field, foot, frame } from "./frame.js";

export const back = (say) => button({ press: "put_away", sign: "back", label: say("label.back"), kind: "round" });

/** The one line on a book's first screen that says which printing it is. Not of the first book, nor of any other whose row of the shelf says nothing of it. */
export const whence = ({ comesFrom }) => comesFrom && html`<button type="button" class="comes-from" data-press="comes_from" data-key="comes-from"><u>${comesFrom.short}</u></button>`;

/** And all of it, on a small sheet with the book. */
export const allOfIt = ({ books }, say, app) => frame({
  kind: "one-book whence",
  crown: crown({ row: back(say) }),
  field: field(draw("view", "low", "bare")),
  wall: html`${book(say, app, "")}<h1 data-key="name">${say("book")}</h1>${books.comesFrom.says.map((one, k) => html`<p class="about" data-key="${k}">${one}</p>`)}${
    foot(button({ press: "put_away", word: say.cards("back_to_book"), kind: "main" }))}`,
});

/** The press on a picture that is a piece of the printed page. All of the picture is the press, and a word on it says so. */
export const opens = (address, say) => html`<button type="button" class="opens" data-press="piece" data-value="${address}"><span class="sign-and-word">${draw("sign", "wide")}<span class="word-on">${say("open_old_page")}</span></span></button>`;

/** That piece alone, as wide as it was made: the very picture that stood there small, and so nothing that stands in no picture. */
export const piece = (address, say) => html`<section class="piece" role="dialog" aria-modal="true" aria-label="${say("old_page")}" data-key="piece" data-of="${address}"><header class="row">${back(say)}<h1>${say("old_page")}</h1></header><div class="moved" tabindex="0" data-key="moved"><div class="print"><img alt="${say("old_page")}" src="${pictures.url(address)}"></div></div></section>`;
