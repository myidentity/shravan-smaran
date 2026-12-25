// The one question before somebody leaves a club: what stays with them, and what with the others.

import { draw } from "../alone/parts.js";
import { back, book, button, crown, field, foot, frame, lean } from "../alone/screens/frame.js";
import { html } from "../html.js";
import { figure } from "../together/figures.js";
import { wrongNow } from "../together/screens/parts.js";

export const leaving = (club, say, app) => frame({
  kind: "our-club rosy leaving",
  crown: crown({
    row: html`${back(say, "our_page")}<p class="where" data-key="where">${club.state.club.name}</p>`,
    more: html`<div class="promise-box" data-key="head"><h1 class="saying-first">${say.leaving("question")}</h1></div>`,
  }),
  field: field(draw("view")),
  wall: html`${lean(figure(club.you.colour, "waves"), "left:34px;--wide:min(150px, 19dvh);--tilt:-4deg")}${book(say, app, "--wide:min(118px, 15dvh);right:40px")}
    <p class="about" data-key="about">${say.leaving("what_stays")}</p>${wrongNow(club, say)}
    ${foot(button({ press: "our_page", word: say.leaving("not_now") }), button({ press: "leave_sure", word: say.leaving("leave"), kind: "main" }))}`,
});
