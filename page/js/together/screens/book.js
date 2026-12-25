// The book is read to all, each in their own language; or it stands still for this reader alone.

import { html } from "../../html.js";
import { button, crown, field, foot, frame } from "../../alone/screens/frame.js";
import { invitation } from "../talk/screens.js";

const presses = (club, say, main) => foot(
  button({ press: "ask", sign: "mic", word: say("ask_for_me") }),
  main,
  club.state.may_discuss && button({ press: "discuss", word: say("stop_and_talk") }),
);

export const listening = (club, say) => frame({
  crown: crown({ row: button({ press: "leave", sign: "back", label: say("label.back"), kind: "round" }) }),
  field: field(html`<p>${club.night?.text(club.line)}</p>`),
  wall: invitation(club, say) || presses(club, say, button({ press: club.held ? "listen" : "pause", word: say(club.held ? "tap_to_listen" : "stop"), kind: "main" })),
});

export const stopped = (club, say) => frame({
  crown: crown({ row: button({ press: "leave", sign: "back", label: say("label.back"), kind: "round" }) }),
  field: field(html`<p>${club.night?.text(club.line)}</p>`),
  wall: invitation(club, say) || presses(club, say, button({ press: "go_on", word: say("and_then"), kind: "main" })),
});
