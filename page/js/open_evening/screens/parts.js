// What the screens of the open evening have in common. Wherever one of the three is to be seen it stands there, and is read out, that the app plays them.

import { figure } from "../../together/figures.js";
import { html } from "../../html.js";
import { headAlone, seated } from "../puppets.js";

export const THREE = [1, 2, 3];

export const nameOf = (say, number) => say.evening("names")[number - 1];

/** A sentence, and what follows it. */
export function halves(text) {
  const end = text.search(/[.!?।]\s/) + 1;
  return end ? [text.slice(0, end), text.slice(end).trim()] : [text, ""];
}

export const where = (say) => html`<p class="where" data-key="where">${say.evening("title")}</p>`;

/** Under their names on the wall. It stands there on every screen and never comes and goes. */
export const playedBy = (say) => html`<p class="played-by" data-key="played">${say.evening("played")}</p>`;

/** One of the three on the wall. They have no microphone, so none is shown. */
export function doll(say, number, { speaks = false, rests = false, up = false } = {}) {
  const name = nameOf(say, number);
  return html`<li class="${speaks && "speaking"}" aria-label="${say.evening(speaks ? "label.speaking" : "label.puppet", { name })}" data-key="played ${number}">${
    seated(number, speaks && "speaks", rests && "rests", up && "up")}<b><span class="its-name">${name}</span></b></li>`;
}

/** Those who listen, on the book's own sheet: small round windows. They are read out by the sentence under them. */
export const windows = (say) => html`<ul class="who no-dots" aria-hidden="true" data-key="who"><li data-key="you"><i class="face">${figure(0, "phones")}</i><span class="its-name">${
  say("you")}</span></li>${THREE.map((number) => html`<li data-key="${number}"><i class="face of-one-played">${headAlone(number)}</i><span class="its-name">${
  nameOf(say, number)}</span></li>`)}</ul>`;

/** Whose words the book puts right, at Svaram's board: only where it is one of the three. */
export function to(evening, say, { whose }) {
  const played = evening.state.people.find(({ id }) => id === whose)?.played;
  return played ? html`<i class="face of-one-played" role="img" aria-label="${say.evening("label.to", { name: nameOf(say, played) })}">${headAlone(played)}</i>` : null;
}
