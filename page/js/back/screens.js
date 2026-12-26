// The first screen of whoever has finished the night: how far she has come, when the book suits her, and what she kept from it.

import { andThen, button, crown, field, foot, frame, notice } from "../alone/screens/frame.js";
import { top } from "../alone/screens/first.js";
import { places } from "../cards/foot.js";
import { html } from "../html.js";
import { HOURS } from "./hour.js";

/** Bare. */
export function home(reader, say, app) {
  const { cards, hour } = reader;
  const anew = button({ press: "restart", word: say.back("once_more") });
  return frame({
    kind: "home",
    crown: crown({ row: top(reader, say, app), more: html`<div class="promise-box" data-key="head"><h1>${say.back("finished")}</h1></div>` }),
    field: field(""),
    wall: html`<h2>${say.back("when")}</h2><div class="times" data-one role="group" aria-label="${say.back("when")}" data-key="hours">${HOURS.map(
      (which) => html`<button type="button" data-press="suits" data-value="${which}" aria-pressed="${String(hour.which === which)}">${say.back("hours")[which]}</button>`)}</div>
      <p class="waits">${say.back("waits")}</p>${notice(reader, say)}
      ${foot(reader.isInside ? andThen(say, "plain") : anew, cards.any.has && button({ press: "share_kept", sign: "give", word: say.back("share"), kind: "main" }))}`,
    tabs: places(cards, say, "book"),
  });
}
