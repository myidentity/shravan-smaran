// "Take Meera out of the club", for whoever started it: the one question before it, and in a club that anybody may find the other one after it. `club.aside`: `{what: "take_out", one}` and
// `{what: "nobody_new", one}`; `one`: who it is about, as `state.page.people` told of them.

import { draw } from "../alone/parts.js";
import { back, button, crown, field, foot, frame, lean } from "../alone/screens/frame.js";
import { html } from "../html.js";
import { free } from "../starting/drawings.js";
import { mayBeFound } from "../together/doors.js";
import { figure } from "../together/figures.js";
import { nameOf } from "../together/people.js";
import { wrongNow } from "../together/screens/parts.js";

const asks = (club, say, question, who, inside) => frame({
  kind: "our-club locked-out",
  crown: crown({
    row: html`${back(say, "our_page")}<p class="where" data-key="where">${club.state.club.name}</p>`,
    more: html`<div class="promise-box" data-key="head"><h1 class="saying-first">${question}</h1></div>`,
  }),
  field: field(draw("view")),
  wall: html`${lean(who, "left:34px;--tilt:-4deg")}${inside}`,
});

/** By invitation it has to be said that the invitation still opens the club; of one that anybody may find that is asked afterwards. */
export function sure(club, say) {
  const { one } = club.aside, name = nameOf(one, say);
  return asks(club, say, say.open_club("take_out_sure", { name }), figure(one.colour), html`<p class="about" data-key="about">${say.open_club("what_they_wrote")}${
    !mayBeFound(club) && ` ${say.open_club("invited_again", { name })}`}</p>${wrongNow(club, say)}${
    foot(button({ press: "our_page", word: say("not_now") }), button({ press: "take_out_sure", value: one.id, word: say.open_club("take_out_yes", { name }), kind: "main" }))}`);
}

/** The place is free again, and whoever was taken out still has the address. */
export const nobodyNew = (club, say) => asks(club, say, say.open_club("nobody_new"), free(), html`<p class="about" data-key="about">${say.open_club("why_nobody_new", { name: nameOf(club.aside.one, say) })}</p>${
  wrongNow(club, say)}${foot(button({ press: "leave_open", word: say.open_club("leave_open") }), button({ press: "let_nobody", word: say.open_club("yes"), kind: "main" }))}`);
