// What she who started the club finds behind the presses of the club's page: somebody who cannot get in, the next day and hour, and the invitation where the phone has no
// way of its own to send it.

import { draw } from "../../alone/parts.js";
import { back, button, crown, field, foot, frame, lean } from "../../alone/screens/frame.js";
import { html } from "../../html.js";
import { addressOf, sentence } from "../../starting/invitation.js";
import { figure } from "../figures.js";
import { asHour, clock, daysToCome, halfHours, when } from "../hour.js";
import { ofTheClub } from "./club_page.js";
import { wrongNow } from "./parts.js";

const top = (club, say) => html`${back(say, "our_page")}<p class="where" data-key="where">${club.state.club.name}</p>`;
const head = (words, under = null) => html`<div class="promise-box" data-key="head"><h1 class="saying-first">${words}</h1>${under && html`<p>${under}</p>`}</div>`;

/** Null when nobody has the name any more: then the club's page is drawn. */
export function lockedOut(club, say) {
  const one = ofTheClub(club, club.aside.id);
  if (!one?.in) return null;
  const { name } = one;
  return frame({
    kind: "our-club locked-out",
    crown: crown({ row: top(club, say), more: head(say("cannot_get_in", { name }), say("why_not")) }),
    field: field(draw("view")),
    wall: html`${lean(figure(one.colour), "left:34px;--tilt:-4deg")}<p class="about" data-key="about">${say("what_stays", { name })}</p>${wrongNow(club, say)}
      ${foot(button({ press: "our_page", word: say("not_now") }), button({ press: "let_in_again", value: one.id, word: say("let_in_again", { name }), kind: "main" }))}`,
  });
}

export function choosing(club, say) {
  const { days, half } = club.aside;
  const all = daysToCome();
  const day = all.find((one) => one.days === days) ?? all[0];
  return frame({
    kind: "our-club rosy choosing",
    crown: crown({ row: top(club, say), more: head(say.starting("when")) }),
    field: field(html`${draw("view", "low", "bare")}<p class="plank" aria-live="polite" data-key="plank"><small>${say(`next.${club.state.club.kind}`)}</small><b>${when(say, asHour(day, half))}</b></p>`),
    wall: html`<div class="days" data-one role="group" aria-label="${say.starting("label.day")}" data-key="days">${all.map((one) => ofADay(one, days, say))}</div>
      <div class="half-hours" data-key="hours">${step("earlier", "less", half > day.from, say)}<label class="hour-of"><select class="the-hour" id="hour" aria-label="${say.starting("label.hour")}">${
      halfHours(day).map((one) => html`<option value="${one}">${clock(say, asHour(day, one))}</option>`)}</select></label>${step("later", "plus", half < halfHours(day).at(-1), say)}</div>
      ${wrongNow(club, say)}${foot(button({ press: "hour_done", sign: "done", word: say("done"), kind: "main" }))}`,
  });
}

const ofADay = ({ days, weekday, date }, chosen, say) => html`<button type="button" data-press="day" data-value="${days}" data-key="${days}" aria-pressed="${String(days === chosen)}">${
  days ? say.starting("short_days")[weekday] : say.starting("today")}<small>${date}</small></button>`;
const step = (press, sign, can, say) => button({ press, sign, label: say.starting(`label.${press}`), kind: "plain", off: !can });

/** The letter stands there to be copied; one press on it marks all of it, for a phone that refuses the copying too. */
export function letter(club, say) {
  const { copied } = club.aside;
  const of = { say, name: club.you.name, club: club.state.club.name, link: club.link };
  const { origin, pathname } = new URL(addressOf(of.link));
  const said = copied === null ? null : say.starting(copied ? "copied" : "not_copied");
  const copy = (word, kind) => button({ press: "copy", sign: "copy", word: say.starting(word), kind });
  return frame({
    kind: "our-club rosy lettered",
    crown: crown({ row: top(club, say), more: head(say.starting("send_this")) }),
    field: field(html`${draw("view", "low", "bare")}<p class="to-copy" aria-label="${say.starting("label.letter")}" data-key="letter">${sentence(of)}<span><i>${origin}</i><i>${pathname}</i></span></p>`),
    wall: html`<p class="notice" role="status" data-key="notice">${said}</p>${copied
      ? foot(copy("copy_again", "plain"), button({ press: "our_page", sign: "club", word: say.starting("to_our_club"), kind: "main" }))
      : foot(button({ press: "our_page", word: say("not_now") }), copy("copy", "main"))}`,
  });
}
