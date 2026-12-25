// What they wrote after a night (5-02): the oldest first, each in the reader's language with the writer's own words open under it.

import { html } from "../../html.js";

/** `club.letters.told`: the server's `letters`. */
export const letters = (club, say) => html`<main class="phone their-letters" data-key="letters">${(club.letters.told?.letters ?? []).map(
  (one) => html`<article data-key="${one.number}"><b>${one.you ? say.letters("you") : one.name}</b><p>${one.words}</p></article>`)}</main>`;
