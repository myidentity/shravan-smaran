// The night's end, and Smaran: her cards.

import { html } from "../html.js";
import { button, foot } from "../screens/parts.js";

/** Where the last line leads. Nobody is in a call here. */
export const nightEnded = (club, say) => html`<main class="screen night-ended">
  <div class="bar">${button(club, { press: "leave", icon: "leave", kind: "small", word: say("leave") })}</div>
  <h1>${say("night_ended")}</h1>
  ${foot(club, say, button(club, { press: "come_in", icon: "mic", word: say("talk"), kind: "go" }))}</main>`;
