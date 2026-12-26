// Who has been added so far, over the field in which the next name is typed: each by name with their figure, the newest last. One row: when it is full the earlier ones are counted.

import { html } from "../html.js";
import { figure } from "../together/figures.js";

export const windowOf = (colour) => html`<i class="face">${figure(colour)}</i>`;

const one = ({ name, colour }) => html`<span class="added">${windowOf(colour)}<b class="its-name">${name}</b></span>`;

/** Read out as a whole, whoever has room in the row. */
export const added = (friends, say) => friends.length > 0 && html`<div class="already" role="img" aria-label="${
  say.starting("label.added", { names: friends.map(({ name }) => name).join(", ") })}" data-key="already">${friends.map(one)}<i class="so-many"></i></div>`;

/** After each drawing: as many of the newest as the row holds, and how many came before them. */
export function fitAdded(app, say) {
  const row = app.querySelector(".already");
  if (!row) return;
  const all = [...row.querySelectorAll(".added")], soMany = row.querySelector(".so-many");
  for (let before = 0; before < all.length; before++) {
    all.forEach((each, k) => (each.hidden = k < before));
    soMany.textContent = before ? say.starting("and_more", { n: say.letters("so_many")[before] }) : "";
    if (row.scrollWidth <= row.clientWidth) return;
  }
}
