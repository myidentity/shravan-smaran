// The two places at the foot of a screen. A root lets a lamp down onto the place she is in; a light at Cards says that some have come. Never a number.

import { draw } from "../alone/parts.js";
import { html } from "../html.js";

/** `here`: "book" or "cards". */
export function places({ any }, say, here) {
  const lit = here !== "cards" && any.today;
  const place = (name, word) => html`<button type="button" data-press="${name}" ${name === here && html`aria-current="page" aria-disabled="true"`} ${
    name === "cards" && lit && html`aria-label="${say.cards("label.cards_are_here")}"`}><span class="bulb ${name === "cards" && lit && "due"}">${
    draw("sign", name)}</span><span class="word-on">${word}</span></button>`;
  return html`<nav class="tabs" aria-label="${say.cards("label.tabs")}" data-key="tabs">${place("book", say.cards("tab_book"))}${place("cards", say.cards("tab_cards"))}</nav>`;
}
