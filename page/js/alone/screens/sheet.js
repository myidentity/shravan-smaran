// The book's own sheet, for whoever reads alone and for a club: pale paper, the sentence that is read as the largest thing on it,
// under it the picture of its moment, and every press low on the cream panel (css/sheet.css). The tree and its lamps are not here;
// what the lamps said, five dabs of the brush beside Back say.

import { html } from "../../html.js";
import { pictures } from "../../pictures.js";
import { levelOf } from "../fits.js";
import { draw } from "../parts.js";
import { opens } from "./aside.js";

/** `row`: what stands at the top: Back first, then `voiceOf`, then the rest; `field`: the words and the picture (`told`); `wall`: the panel. */
export const paper = ({ kind = "", row, field, wall }) =>
  html`<main class="phone sheet ${kind}"><header class="crown" data-key="crown"><div class="row">${row}</div></header>${field}<section class="wall" data-key="wall">${wall}</section></main>`;

/** What the tree's lamps said, on paper: "heard" (somebody is heard, or an answer is being said), "thinks"; and nothing where the book "stands" still: dabs that do not move told nobody anything. */
export const voiceOf = (how) => (how === "stands" ? null : draw("voiceOf", how));

/** The picture of the moment that `reader.line` belongs to: her own line, never how far she has come, another's place or a sentence under an answer.
 * `say`: from a screen on which a piece of the printed page can be opened. */
export function moment({ night, line }, say = null) {
  pictures.follow(night, line);
  return pictures.scene(say && night?.printed && opens(pictures.now, say));
}

/** The sentence that is being read, with its neighbours where there is room, and under it the picture of its moment. `below`: what else decides how
 * much room there is; `say`: see `moment`. */
export function told(reader, below = "", say = null) {
  const { night, line, language } = reader;
  const scene = moment(reader, say);
  if (!night) return html`<section class="field words" data-key="field"></section>${scene}`;
  const key = `sheet ${language} ${line} ${innerWidth} ${innerHeight} ${pictures.has(pictures.now)} ${below}`;
  const level = levelOf(key);
  const beside = (n, most, where) => level <= most && night.has(n) && html`<p class="${where}" data-key="${n}">${night.text(n)}</p>`;
  return html`<section class="field words fits-${level}" data-fits="${key}" data-key="field">${beside(line - 1, 1, "before")}
    <p class="now" data-key="${line}" aria-current="true"><b>${night.text(line)}</b></p>${beside(line + 1, 0, "after")}</section>${scene}`;
}
