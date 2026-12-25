// What a reader sees of the talk: the invitation over the book, the talk itself, and why it is over.

import { html } from "../../html.js";
import { button, crown, field, foot, frame } from "../../alone/screens/frame.js";

/** Over the listening screen, while the book plays on: whoever has not begun to talk is asked for half a minute. Nothing else is there. */
export const invitation = (club, say) => club.state.discussion && club.left(club.state.discussion.invited_ms) > 0 && html`<aside data-key="invitation">
  ${button({ press: "join", word: say("join") })}${button({ press: "not_now", word: say("not_now") })}</aside>`;

/** One sentence in the club's room: why the talk ended that this reader was in. */
export const whyOver = (club, say) => club.state.over && html`<p role="status" data-key="over">${say(`over.${club.state.over}`)}</p>`;

export const talk = (club, say) => frame({
  crown: crown({ row: button({ press: "leave", sign: "back", label: say("label.back"), kind: "round" }) }),
  field: field(""),
  wall: html`<h1>${say("talk")}</h1>${foot(club.you.in_book && button({ press: "go_on", word: say("and_then"), kind: "main" }))}`,
});
