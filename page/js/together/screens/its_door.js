// Who may find the club, for whoever started one that anybody may find: a small screen behind the club's name on its page. What can be made of it now is the server's to say (`page.doors`).

import { draw } from "../../alone/parts.js";
import { back, button, crown, field, foot, frame } from "../../alone/screens/frame.js";
import { html } from "../../html.js";
import { writtenIn } from "../doors.js";
import { wrongNow } from "./parts.js";

/** The press that makes the club's door this one. To `off` two lead: from the shelf, and from where nobody new comes in. */
const PRESS = { open: () => "put_back", shut: () => "let_nobody", off: (now) => (now === "shut" ? "let_people" : "take_off") };

/** The board hangs in the tree while anybody may find it; else it has been taken down and leans on the wall. */
export function itsDoor(club, say) {
  const { name, door } = club.state.club, doors = club.state.page?.doors;
  if (!doors) return null; // somebody else has it now, or this page is not told any more
  return frame({
    kind: `our-club rosy who-finds ${door !== "open" && "is-down"}`,
    crown: crown({ row: back(say, "our_page"), more: html`<div class="promise-box" data-key="head"><h1 class="saying-first" role="status">${say.open_club(`door_head.${door}`)}</h1></div>` }),
    field: field(html`${draw("view", "low", "bare")}<p class="plank" data-key="plank"><b class="own" lang="${writtenIn(name)}">${name}</b></p>`),
    wall: html`<p class="about" data-key="about">${say.open_club(`door_says.${door}`)} ${say.open_club("takes_out")}</p>${wrongNow(club, say)}${
      foot(doors.map((one) => PRESS[one](door)).map((press) => button({ press, word: say.open_club(press) })), button({ press: "our_page", sign: "club", word: say.starting("to_our_club"), kind: "main" }))}`,
  });
}
