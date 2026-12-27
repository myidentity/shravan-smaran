// The first screen, for whoever has nobody to read with, where no club stands that anybody may join (`../../clubs/screens.js` has the shelf of them); and that the evening is over for today.

import { draw } from "../../alone/parts.js";
import { back, book, button, crown, field, foot, frame, isDark, lean, notice, seeking, together } from "../../alone/screens/frame.js";
import { html } from "../../html.js";
import { herClub } from "../../keep.js";
import { puppet } from "../puppets.js";
import { halves, nameOf, THREE } from "./parts.js";

const asLine = (evening) => ({ notice: evening.trouble ? "did_not_work" : null, server: evening.connection });

/** Whoever is in a club already starts none here. */
export const startAClub = (evening, say, kind = "plain") => evening.startsClubs && evening.starting.canStart && button({ press: "start_a_club", sign: "club", word: say.evening("start_own"), kind });

/** One quiet line for her, in the place of that press. Only where this phone can open her club: she may have come into it on another one. */
const toHerClub = ({ visit }, say) => visit?.club && herClub() !== null && html`<button type="button" class="to-her-club" data-press="to_her_club"><u>${
  say.starting("to_club", { club: visit.club.name })}</u></button>`;

/** The server has not said yet whether she is in one. */
export const awaited = (evening, say) => frame({
  kind: "sunny awaited",
  crown: crown({ row: back(say, "back") }),
  field: field(null),
  wall: html`<p class="meta" data-key="meta">${isDark(asLine(evening)) && seeking(say)}</p>`,
});

export function nobody(evening, say) {
  const hang = (number) => html`<li aria-label="${say.evening("label.puppet", { name: nameOf(say, number) })}" data-key="${number}">${puppet(number)}<span>${nameOf(say, number)}</span></li>`;
  const [all, real] = say.evening("not_real");
  return frame({
    kind: "sunny",
    crown: crown({ row: back(say, "back"), more: html`${draw("leaves")}<div class="promise-box"><h1 class="saying-first">${together(say.evening("nobody"), 2)}</h1></div>` }),
    field: field(html`<ul class="puppets">${THREE.map(hang)}</ul>`),
    wall: html`<h1 data-key="title">${together(say.evening("title"), 2)}</h1><p class="about" data-key="about">${say.evening("about")}</p><p class="played" data-key="played">${all}<br>${real}</p>
      ${notice(asLine(evening), say)}${foot(startAClub(evening, say), button({ press: "join_now", sign: "play", word: say.evening("join"), kind: "main" }))}${toHerClub(evening, say)}`,
  });
}

/** Whichever top it was. The book is there all the same, and so is a club of one's own: no other page leads to it. */
export function overForToday(evening, say, app) {
  const [over, here] = halves(say.evening("over_today"));
  return frame({
    kind: "door",
    crown: crown({ row: back(say, "back"), more: html`${draw("leaves")}<div class="promise-box"><h1 class="saying-first" role="status">${together(over, 2)}</h1><p>${here}</p></div>` }),
    field: field(draw("view")),
    wall: html`${lean(draw("reader", "closed", "phones"), "left:30px;--wide:min(186px, 23dvh);--tilt:6deg")}${book(say, app, "--wide:min(140px, 17dvh);right:36px")}
      ${foot(startAClub(evening, say), button({ press: "read_to_me", sign: "play", word: say("read_to_me"), kind: "main" }))}${toHerClub(evening, say)}`,
  });
}
