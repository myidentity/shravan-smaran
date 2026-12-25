// The book's own sheet, for whoever reads alone and for a club: pale paper, the sentence that is read as the largest thing on it,
// under it the picture of its moment, and every press low on the cream panel. The tree and its lamps are not here; what the lamps
// said, three small lights at the sheet's top say.

import { html } from "../../html.js";
import { pictures } from "../../pictures.js";
import { levelOf } from "../fits.js";

/** `row`: what stands at the top (Back first); `tells`: what the three lights say: "heard" (somebody is heard), "still" (the book
 * stands), "thinks", "said" (an answer is being said), or null; `field`: the words and the picture; `wall`: the panel. */
export const paper = ({ kind = "", row, tells = null, field, wall }) =>
  html`<main class="phone paper ${kind}"><header class="crown" data-key="crown"><div class="row">${row}</div>${
    tells && html`<span class="tells ${tells}" data-key="tells" aria-hidden="true"><i></i><i></i><i></i></span>`}</header>${field}<section class="wall" data-key="wall">${wall}</section></main>`;

/** What is read on the sheet, and under it the picture of the moment that `reader.line` belongs to: her own line, never how far
 * she has come, another's place or a sentence under an answer. `inside`: the words; without them the sentence that is being read,
 * with its neighbours where there is room. `below`: what else decides how much room there is. */
export function told(reader, inside = null, below = "") {
  const { night, line, language } = reader;
  pictures.follow(night, line);
  if (!night) return html`<section class="field words" data-key="field"></section>${pictures.scene()}`;
  const key = `sheet ${language} ${line} ${innerWidth} ${innerHeight} ${pictures.has(pictures.now)} ${below}`;
  const level = levelOf(key);
  const beside = (n, most) => level <= most && night.has(n) && html`<p data-key="${n}">${night.text(n)}</p>`;
  const sentence = html`${beside(line - 1, 1)}<p class="now" data-key="${line}" aria-current="true"><b>${night.text(line)}</b></p>${beside(line + 1, 0)}`;
  return html`<section class="field words fits-${level}" data-fits="${key}" data-key="field">${inside ?? sentence}</section>${pictures.scene()}`;
}
