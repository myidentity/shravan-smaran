// A question for this reader alone, aloud: the same steps and the same look as for somebody who reads alone.

import { html } from "../../html.js";
import { button, crown, field, foot, frame } from "../../alone/screens/frame.js";

export const ask = (club, say) => frame({
  crown: crown({ row: button({ press: "go_on", sign: "back", label: say("label.back"), kind: "round" }) }),
  field: field(""),
  wall: html`<h1>${club.asking?.question || club.asking?.heard}</h1><p class="answer">${club.asking?.answer}</p>
    ${foot(button({ press: "done", word: say("done") }), button({ press: "go_on", word: say("and_then"), kind: "main" }))}`,
});
