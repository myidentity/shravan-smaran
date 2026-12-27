// The place where one says what one would like, typed or aloud: the same at the shelf of books and at the shelf of clubs (`../clubs/`). `shelf` is the model (`model.js`, or the one of the clubs).

import { draw } from "../alone/parts.js";
import { button } from "../alone/screens/frame.js";
import { html } from "../html.js";
import { LETTERS } from "./model.js";
import { canRecord } from "./recording.js";

export const title = (words) => html`<h1 tabindex="-1" data-head data-key="head">${words}</h1>`;
export const sentence = (words, more = null) => html`<p class="told-you" role="status" tabindex="-1" data-head data-key="told"><span>${words}</span>${more && html`<span>${more}</span>`}</p>`;
export const looksAlong = (words) => html`<p class="told-you looks" role="status" tabindex="-1" data-head data-key="told">${draw("voiceOf", "thinks")}<span>${words}</span></p>`;
export const examples = (shelf) => html`<div class="examples" data-key="examples">${shelf.told.examples.map((one, k) => button({ press: "example", value: k + 1, word: one, kind: "" }))}</div>`;

/** Her words are put into the field by the page (`page.js`): a drawing never touches them. `what` is asked here, `ask` is what the press does; `within`: the first stands in the field, too, while it is
 * empty. */
export function asks(shelf, say, { what, ask, within = false }) {
  const isBusy = shelf.phase === "looks", off = html`aria-disabled="true"`;
  return html`<div class="mood" data-key="mood"><textarea rows="1" maxlength="${LETTERS}" enterkeyhint="send" aria-label="${what}" ${within && html`placeholder="${what}"`} ${isBusy && html`readonly`}></textarea>${
    canRecord() && html`<button type="button" class="mic" data-press="speak_shelf" aria-label="${say("label.speak")}" ${isBusy && off}>${draw("sign", "mic")}</button>`}<button type="button" class="sends" data-press="ask_shelf" aria-label="${
    ask}" ${(isBusy || !shelf.words.trim()) && off}>${draw("sign", "send")}</button></div>`;
}

/** She is heard where she would have typed. Until the phone has opened her microphone nothing says that she is. */
export function isHeard({ mic: { state, phoneAsks } }, say) {
  const isOpen = state === "open", words = isOpen ? say("hears_you") : phoneAsks && say("press_allow");
  return html`<div class="mood is-heard ${!isOpen && "not-yet"}" data-key="hears" role="status"><span class="open-now">${draw("sign", "mic")}</span><span class="says">${words}</span>${
    button({ press: "done_speaking", sign: "done", word: say("done"), kind: "done-now", off: !isOpen })}</div>`;
}

/** The press that lets her say it once more, or type it where this phone records nothing. */
export const aloud = (say) => (canRecord() ? { press: "speak_shelf", sign: "mic", word: say("label.speak") } : { press: "type_shelf", sign: "pen", word: say("type_instead") });
