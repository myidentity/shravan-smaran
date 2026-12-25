// The book is read to her, or stands still.

import { html } from "../html.js";
import { sign } from "../signs.js";
import { band } from "./band.js";
import { minutes } from "./door.js";
import { button, enough, foot } from "./parts.js";
import { ruler } from "./ruler.js";

/** The frame that reading, pausing and asking share. */
export const book = (club, say, middle, buttons, kind = "") => html`<main class="screen reading ${kind}">
  <div class="bar">${button(club, { press: "leave", icon: "leave", kind: "small", word: say("leave") })}
    <div class="night"><h1>${say("night")}</h1><p>${club.night && html`${sign("hourglass", 16)}
      <span>${minutes(club.night.minutesFrom(club.line), say)}</span>`}</p></div><span class="balance"></span></div>
  ${ruler(club, say)}${middle}
  ${foot(club, say, buttons, "book-foot")}</main>`;

export const pair = (left, right) => html`<div class="pair" data-key="pair">${left ?? html`<span></span>`}${right}</div>`;

export const askButton = (club, say) => club.state.enough ? enough(say) : button(club, { press: "ask", icon: "mic", word: say("ask"), kind: "plain wordy" });

export function reading(club, say) {
  const paused = club.place !== "reading";
  const again = button(club, { press: "say_line", icon: "again", word: say("again") });
  const main = paused
    ? { press: "go_on", icon: "play", word: say("and_then") }
    : { press: "pause", icon: "pause", word: say("pause") };
  return book(club, say, lines(club), [pair(again, askButton(club, say)), button(club, { ...main, kind: "go" })]);
}

export const heldBack = (club, say) =>
  book(club, say, lines(club), button(club, { press: "listen", icon: "speaker", word: say("tap_to_listen"), kind: "go", size: 44 }), "held");

function lines(club) {
  const { night, line } = club;
  if (!night) return html`<div class="lines" data-key="lines"></div>`;
  const shown = band(club);
  const beside = (kind, text) => !shown.long && html`<div class="${kind}" data-key="${kind}"><p class="book-text">${text}</p></div>`;
  return html`<div class="lines" data-key="lines">${beside("before", night.has(line - 1) && night.text(line - 1))}
    <div class="band ${shown.long && "long"}" data-key="band"><p class="book-text" aria-current="true">${shown.text}</p></div>
    ${beside("after", night.has(line + 1) && night.text(line + 1))}</div>`;
}
