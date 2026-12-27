// The door of a club that anybody may find, for whoever is nobody there yet: the club leads, and nobody is named, for the server names nobody to them. They are told once who can read what is
// written there. And the same door once nobody new comes in.

import { draw } from "../../alone/parts.js";
import { book, button, crown, field, foot, frame, lean, pair, together } from "../../alone/screens/frame.js";
import { html } from "../../html.js";
import { writtenIn } from "../doors.js";
import { itsFigure, meta, nameField, said, thisIsMe } from "./guest.js";
import { languages } from "./way_in.js";

const LONG = 30; // letters of the club's name: more than this is set smaller

const arrow = (say) => button({ press: "back_to_clubs", sign: "back", label: say("label.back"), kind: "round" });
const asWritten = (words, kind) => html`<span class="${kind} own" lang="${writtenIn(words)}">${words}</span>`;

/** The field stands in the same order here and in `writesHere`, or the keyboard closes on the way from one to the other. */
export function openDoor(club, say, app) {
  const { name, about, door } = club.state.club;
  return frame({
    kind: "friend-door names-one open-door",
    crown: crown({ row: html`${arrow(say)}${languages(club, say)}`, more: html`${draw("leaves")}<div class="promise-box" data-key="head"><h1 class="saying-first ${name.length > LONG && "long-name"}">${asWritten(name, "club-name")}</h1>${
      about && html`<p data-key="about">${asWritten(about, "its-about")}</p>`}${door === "ours" && html`<p data-key="by-us">${say.clubs("by_us")}</p>`}</div>` }),
    field: field(draw("view")),
    wall: html`${lean(itsFigure(club, say), "left:30px;--wide:min(150px, 18dvh);--tilt:-3deg")}${book(say, app, "--wide:min(114px, 14dvh);right:42px")}
      <p class="about" data-key="about">${say.clubs("anybody_reads")}</p>${meta(club, say)}
      <h2 class="who-are-you" data-key="who-are-you">${say.starting("who_are_you")}</h2><div class="typing" data-key="typing">${nameField(say, "your-name")}</div>${said(club, say)}${
      foot(pair(button({ press: "back_to_clubs", word: say.clubs("back") }), thisIsMe(club, say)))}`,
  });
}

/** With the keyboard open: one figure, one field, one press. */
export const writesHere = (club, say) => frame({
  kind: "friend-door names-one typed open-door",
  crown: crown({ row: html`${arrow(say)}<p class="where own" lang="${writtenIn(club.state.club.name)}" data-key="where">${club.state.club.name}</p>` }),
  field: field(draw("view", "low", "bare")),
  wall: html`${lean(itsFigure(club, say), "left:30px;--wide:112px;--tilt:-3deg")}<div class="typing" data-key="typing">${nameField(say, "ask")}${thisIsMe(club, say)}</div>${said(club, say)}`,
});

/** Nothing to type, and somewhere to go. */
export const doorIsShut = (_, say) => frame({
  kind: "friend-door",
  crown: crown({ row: arrow(say), more: html`${draw("leaves")}<div class="promise-box" data-key="head"><h1 class="saying-first" role="status">${together(say.open_club("door_shut"), 2)}</h1></div>` }),
  field: field(draw("view")),
  wall: foot(button({ press: "back_to_clubs", sign: "club", word: say.clubs("all"), kind: "main" })),
});
