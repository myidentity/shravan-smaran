// The club's room: who is here, before the book and after it; and the count before the book begins for all.

import { html } from "../../html.js";
import { button, crown, field, foot, frame } from "../../alone/screens/frame.js";
import { whyOver } from "../talk/screens.js";

export const here = (club, say) => frame({
  crown: crown({ row: button({ press: "leave", sign: "back", label: say("label.back"), kind: "round" }) }),
  field: field(""),
  wall: html`<h1>${club.here.map((one) => one.name || say("guest")).join(", ")}</h1>${whyOver(club, say)}
    ${foot(club.you.in_book ? button({ press: "go_on", word: say("and_then"), kind: "main" }) : button({ press: "start", word: say("start_book"), kind: "main" }))}`,
});

export const count = (club, say) => frame({
  crown: crown({ row: "" }),
  field: field(""),
  wall: html`<h1>${Math.ceil(Math.max(0, club.left(club.state.count.left_ms)) / 1000)}</h1>${foot(button({ press: "wait", word: say("not_yet"), kind: "main" }))}`,
});
