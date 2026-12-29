// The places at the foot of a screen: three, and at "/" a fourth, the shelf of books; without the one of the clubs where the reader's language is not spoken in them. A root lets a lamp down onto the place she is in; a light at Cards says that some have come, one at Club that somebody of it has
// written. Never a number.

import { draw } from "../alone/parts.js";
import { html } from "../html.js";

/** The light at a place, with the word that says what it is for: a dot alone was not understood. */
const light = (word) => html`<i class="says-so">${word}</i>`;

/** `here`: "book", "shelf", "cards" or "club". `clubLight` and `hasShelf` are of "/" only: on the club's own page nothing is new, and a club has the book that it reads. */
export function places({ any, clubLight = false, hasShelf = false }, say, here) {
  const hasClub = say.leadsToClubs !== false; // on a page of a club nothing is said of it
  const lit = { cards: here !== "cards" && any.today && say.cards("label.cards_are_here"), club: here !== "club" && clubLight && say.letters("label.club_is_new") };
  const words = { cards: say.cards("today"), club: say.letters("new") };
  const place = (name, word) => html`<button type="button" data-press="${name}" ${name === here && html`aria-current="page" aria-disabled="true"`} ${
    lit[name] && html`aria-label="${lit[name]}"`}><span class="bulb ${lit[name] && "due"}">${
    draw("sign", name)}${lit[name] && light(words[name])}</span><span class="word-on">${word}</span></button>`;
  return html`<nav class="tabs" aria-label="${say.cards("label.tabs")}" data-key="tabs">${place("book", say.cards("tab_book"))}${hasShelf && place("shelf", say.shelf("tab"))}${place("cards", say.cards("tab_cards"))}${
    hasClub && place("club", say.cards("tab_club"))}</nav>`;
}
