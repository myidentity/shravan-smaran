// What the screens are put together from.

import { html } from "../html.js";
import { sign } from "../signs.js";

/** `press` is what it does (see presses.js); without a word the sign needs a `label`. */
export function button(club, { press, icon, word = null, label = null, kind = "plain", size, value = null }) {
  const big = size ?? { go: 32, small: 23 }[kind] ?? 26;
  return html`<button type="button" class="${kind}" data-press="${press}" ${value && html`data-value="${value}"`}
    ${label && html`aria-label="${label}"`} ${club.busy && club.pressedOn === `${press} ${value}` && html`aria-busy="true"`}>
    ${sign(icon, big, kind === "go" ? 2.4 : 2.2)}${word && html`<span>${word}</span>`}</button>`;
}

/** The foot of a screen. The sentence of a press that did not work lies over the empty space above it. */
export const foot = (club, say, buttons, kind = "") => html`<div class="foot ${kind}" data-key="foot">
  ${trouble(club, say)}${buttons}</div>`;

/** What is wrong now: a press that did not work, a line to the server that is dark, a microphone that has closed by itself. */
export const trouble = (club, say, kind = "") => html`<p class="trouble ${kind} ${isDark(club) && "searching"}" role="status">${
  club.trouble ? say("did_not_work") : isDark(club) ? say("searching") : club.wasLong && say("was_long")}</p>`;

const isDark = (club) => !club.trouble && club.connection.isDark;

/** In the place of a button that would open a microphone, when no call can be had any more today. */
export const enough = (say) => html`<p class="enough" data-key="enough" role="status">${say("enough")}</p>`;

export const nameOf = (person, say) => person.name.trim() || say("guest");

/** Everybody keeps the colour the server gave them; there are five, and the first is the inviter's. */
export const colourOf = ({ colour }) => (colour === 0 ? 0 : 1 + ((colour - 1) % 4));

export function firstLetter(name) {
  const [first] = window.Intl?.Segmenter ? new Intl.Segmenter().segment(name) : [{ segment: [...name][0] }];
  return first.segment.toLocaleUpperCase();
}

export const face = (person, say, wide, extra = null) =>
  html`<span class="face person-${colourOf(person)}" style="--wide:${wide}px">${firstLetter(nameOf(person, say))}${extra}</span>`;
