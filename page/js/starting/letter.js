// The invitation as a letter that can be copied, for a phone that has no way of its own to send it, or refuses it. On the page where a club is started and on the club's own.

import { draw } from "../alone/parts.js";
import { button, crown, field, foot, frame } from "../alone/screens/frame.js";
import { html } from "../html.js";
import { addressOf, sentence } from "./invitation.js";

/** `invitation`: {say, name, club, link}. `copied`: true or false once she has pressed "Copy", else null. `away`: the press that leads to the club's page. */
export function letter({ say, ...about }, copied, { copy = "copy", away = "to_our_club" } = {}) {
  const invitation = { say, ...about };
  const [host, path] = addressOf(about.link).split(/(?=\/c\/)/);
  const again = button({ press: copy, sign: "copy", word: say.starting("copy_again") });
  return frame({
    kind: "rosy",
    crown: crown({
      row: html`${button({ press: away, sign: "back", label: say("label.back"), kind: "round" })}<p class="where" data-key="where">${about.club}</p>`,
      more: html`<div class="promise-box" data-key="head"><h1 class="saying-first">${say.starting("send_this")}</h1></div>`,
    }),
    field: field(html`${draw("view", "low", "bare")}<p class="to-copy" role="group" aria-label="${say.starting("label.letter")}" data-key="letter">${sentence(invitation)}<span><i>${host}</i><i>${path}</i></span></p>`),
    wall: html`<p class="notice" role="status" data-key="notice">${copied !== null && say.starting(copied ? "copied" : "not_copied")}</p>${foot(
      copied ? again : button({ press: away, word: copied === null ? say("not_now") : say.starting("i_copied_it") }), // it did not do it, so the sentence asks her to
      copied ? button({ press: away, sign: "club", word: say.starting("to_our_club"), kind: "main" }) : button({ press: copy, sign: "copy", word: say.starting("copy"), kind: "main" }),
    )}`,
  });
}
