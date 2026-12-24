// While the phone asks whether this page may use the microphone, and after it said no.

import { html } from "../html.js";
import { sign } from "../signs.js";
import { button, foot } from "./parts.js";

const YES = "Allow"; // as the phone writes it on its own button

export const phoneAsks = (club, say) => html`<main class="screen phone-asks">
  <div class="finger" role="img" aria-label="${say("label.press_word", { word: YES })}">
    <svg aria-hidden="true" width="64" height="30" viewBox="0 0 64 30"><path d="M32 0L64 31H0Z" fill="var(--now)" /></svg>
    <div aria-hidden="true">${sign("pointing", 92, 1.7)}<span lang="en">${YES}</span></div></div></main>`;

// Safari on an iPhone has the page's own menu beside the address, Chrome two sliders.
const isSafari = () => /iPhone|iPad/.test(navigator.userAgent) && !/CriOS|FxiOS/.test(navigator.userAgent);

export function phoneSaidNo(club, say) {
  const beside = isSafari() ? "page_menu" : "sliders";
  const step = (label, inside) => html`<li class="step" aria-label="${label}">${inside}</li>`;
  const then = html`<li class="then" aria-hidden="true">${sign("next", 22, 2.8)}</li>`;
  return html`<main class="screen phone-no">
    <div class="said"><span>${sign("mic_off", 104)}</span><h1>${say("mic_is_off")}</h1></div>
    <div class="way"><div class="address" aria-hidden="true"><span>${sign(beside, 26)}</span><i></i></div>
      <ol>${step(say("label.press_sign"), sign(beside, 46))}${then}${step(say("label.press_mic"), sign("mic", 50))}${then}
        ${step(say("label.press_word", { word: YES }), html`<span lang="en">${YES}</span>`)}</ol></div>
    ${foot(club, say, [
      button(club, { press: "listen_only", icon: "speaker", word: say("listening_enough") }),
      button(club, { press: "mic_again", icon: "mic", word: say("again"), kind: "go" }),
    ])}</main>`;
}
