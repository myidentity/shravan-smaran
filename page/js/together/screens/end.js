// After the last line.

import { html } from "../../html.js";
import { button, crown, field, foot, frame } from "../../alone/screens/frame.js";

export const ended = (club, say) => frame({
  crown: crown({ row: button({ press: "leave", sign: "back", label: say("label.back"), kind: "round" }) }),
  field: field(""),
  wall: html`<h1>${say("the_end")[0]}</h1>${foot(button({ press: "come_in", word: say("talk_with_others"), kind: "main" }))}`,
});
