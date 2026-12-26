// The way through a club that writes, in three small steps over the presses of its page: read the night, write to them, read what they wrote. The one that is hers now is lit,
// what is done has a tick.

import { draw } from "../../alone/parts.js";
import { html } from "../../html.js";
import { nightName } from "../../night.js";

/** `night`: the one they are about. `hasRead`: she has finished it; until then `left` says how much of it is before her. `hasWritten`: she herself. `theirs`: somebody else has. */
export function steps({ night, hasRead, left, hasWritten, theirs }, say) {
  const word = [say.letters("step.read", { night: nightName(say, night) }), say.letters("write"), say.letters("step.theirs")];
  const done = [hasRead, hasWritten, false];
  const now = !hasRead ? 0 : theirs ? 2 : hasWritten ? null : 1; // she alone has written: there is nothing to do but wait
  return html`<ol class="way-of-it" aria-label="${say.letters("label.steps")}" data-key="steps">${word.map((one, k) =>
    html`<li class="${done[k] && "past"}" ${k === now && html`aria-current="step"`} ${done[k] && html`aria-label="${say.letters("label.done", { step: one })}"`}><i aria-hidden="true">${
      done[k] ? draw("sign", "done") : k + 1}</i><span>${one}${k === 0 && !hasRead && left && html` <small data-key="left">${left}</small>`}</span></li>`)}</ol>`;
}
