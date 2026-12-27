// What she who started the club finds behind the presses of the club's page: somebody of the club, who cannot get in or is to be taken out, the next day and hour, and the invitation where the phone
// has no way of its own to send it. Who may find the club: `its_door.js`.

import { draw } from "../../alone/parts.js";
import { back, button, crown, field, foot, frame, lean } from "../../alone/screens/frame.js";
import { html } from "../../html.js";
import { chooser } from "../../starting/chooser.js";
import { asHour, inIndia } from "../../starting/days.js";
import { letter as theLetter } from "../../starting/letter.js";
import { mayBeFound } from "../doors.js";
import { figure } from "../figures.js";
import { when } from "../hour.js";
import { nameOf } from "../people.js";
import { ofTheClub } from "./club_page.js";
import { wrongNow } from "./parts.js";

const top = (club, say) => html`${back(say, "our_page")}<p class="where" data-key="where">${club.state.club.name}</p>`;
const head = (words, under = null) => html`<div class="promise-box" data-key="head"><h1 class="saying-first">${words}</h1>${under && html`<p>${under}</p>`}</div>`;

/** Null when nobody has the name any more: then the club's page is drawn. */
export function lockedOut(club, say) {
  const one = ofTheClub(club, club.aside.id);
  if (!one?.in) return null;
  const name = nameOf(one, say);
  const out = button({ press: "take_out", value: one.id, word: say.open_club("take_out", { name }) });
  if (mayBeFound(club) || !one.name.trim()) return onlyOut(club, say, one, name, out); // no name waits there, or there is none
  return frame({
    kind: "our-club locked-out",
    crown: crown({ row: top(club, say), more: head(say("cannot_get_in", { name }), say("why_not")) }),
    field: field(draw("view")),
    wall: html`${lean(figure(one.colour), "left:34px;--tilt:-4deg")}<p class="about" data-key="about">${say("what_stays", { name })}</p>${wrongNow(club, say)}
      ${foot(out, button({ press: "let_in_again", value: one.id, word: say("let_in_again", { name }), kind: "main" }))}`,
  });
}

const onlyOut = (club, say, one, name, out) => frame({
  kind: "our-club locked-out",
  crown: crown({ row: top(club, say), more: head(name) }),
  field: field(draw("view")),
  wall: html`${lean(figure(one.colour), "left:34px;--tilt:-4deg")}${wrongNow(club, say)}${foot(out, button({ press: "our_page", sign: "club", word: say.starting("to_our_club"), kind: "main" }))}`,
});

export function choosing(club, say) {
  const now = inIndia();
  return frame({
    kind: "our-club rosy choosing",
    crown: crown({ row: top(club, say), more: head(say.starting("when")) }),
    field: field(html`${draw("view", "low", "bare")}<p class="plank" aria-live="polite" data-key="plank"><small>${say(`next.${club.state.club.kind}`)}</small><b>${when(say, asHour(now, club.aside))}</b></p>`),
    wall: html`${chooser(say, now, club.aside)}${wrongNow(club, say)}${foot(button({ press: "hour_done", sign: "done", word: say("done"), kind: "main" }))}`,
  });
}

/** The invitation, to be copied. */
export const letter = (club, say) => theLetter({ say, name: club.you.name, club: club.state.club.name, link: club.link }, club.aside.copied, { away: "our_page" });
