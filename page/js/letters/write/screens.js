// Writing a letter (5-03): a field, who will read it and when, and "Send".

import { back, button, crown, field, foot, frame } from "../../alone/screens/frame.js";
import { html } from "../../html.js";
import { nightName } from "../../night.js";
import { figure } from "../../together/figures.js";
import { readsLater, whoReads } from "./readers.js";

/** Near the end only, and never as a number. */
const stillFits = ({ full }, say) => html`<div class="still-fits" data-key="fits"><i role="img" aria-label="${say.letters("label.room_left")}" style="--full:${Math.round(100 * full)}%"></i><span role="status">${
  say.letters(full >= 1 ? "is_full" : "nearly_full")}</span></div>`;

/** Why it was not sent. That there was nothing to see in it is not said: nothing happens. */
function said({ why, mayWrite }) {
  if (why === "day" || !mayWrite) return "all_today";
  return why && why !== "nothing" ? "not_sent" : null;
}

/** The words in the field are its first ones only: from then on it is hers, and a drawing leaves it alone. The break before them is the one that a browser drops. */
export function writing(club, say) {
  const { letters } = club;
  const key = said(letters);
  return frame({
    kind: "sunny writing-one",
    crown: crown({ row: html`${back(say, "write_back")}<h1 class="where" data-key="where">${say.letters("after_night", { night: nightName(say, club.aside.night) })}</h1>` }),
    field: field(html`<div class="letter" data-key="letter">${figure(club.you.colour)}<p class="from">${say.letters("you")}</p><textarea id="letter" aria-label="${say.letters("your_words")}" ${
      letters.sending && html`readonly`}>\n${letters.draft}</textarea>${letters.isNearlyFull && stillFits(letters, say)}</div>`),
    wall: html`<p class="read-by" data-key="read-by">${letters.told && whoReads(letters.told.readers, club.language, say)}</p>${
      readsLater(club.state.page?.people ?? [], club.aside.night) && html`<p class="read-when" data-key="read-when">${say.letters("when_they_finish")}</p>`}<p class="notice" role="status" data-key="notice">${key && say.letters(key)}</p>${
      foot(button({ press: "letter_send", sign: "send", word: say.letters("send"), kind: "main", off: !letters.canSend }))}`,
  });
}
