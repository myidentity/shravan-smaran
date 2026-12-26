// The first screen of whoever has finished the night: how far she has come, when the book suits her, and what she kept from it.

import { draw } from "../alone/parts.js";
import { button, crown, field, foot, frame, notice, shareKept } from "../alone/screens/frame.js";
import { top } from "../alone/screens/first.js";
import { places } from "../cards/foot.js";
import { html } from "../html.js";
import { moonRead, moonToCome, timeSign } from "./drawings.js";
import { HOURS } from "./hour.js";

/** The nights of the book, the first one first: one more night is one more row. `under` stands under its name. */
export const NIGHTS = [
  { number: 1, isHere: true, name: (say) => say("night"), under: (say) => say("part") },
  { number: 2, isHere: false, name: (say) => say.back("night_two"), under: (say) => say.back("not_here_yet") },
];

/** From the day after she chose on, one sentence greets her with her hour. */
function head({ hour, cards }, say) {
  const greets = hour.isLater && html`<p data-key="greets">${say.back(`greets.${hour.which}`)} ${say.back(cards.any.today ? "cards_here" : "book_here")}</p>`;
  return html`<div class="promise-box" data-key="head"><h1>${say.back("finished")}</h1>${greets}</div>`;
}

const sign = (name) => draw("sign", name);

/** Inside a second reading the press goes on where she stopped, and has the light of the place one is in. Else it begins anew. No minutes stand here in either case. */
function pressOf({ isInside }, say) {
  const said = (word) => html`<span class="word-on">${word}</span>`;
  if (isInside) return { press: "go_on", word: say("and_then"), does: html`<span class="does goes-on">${said(say("and_then"))}${sign("play")}</span>` };
  return { press: "restart", word: say.back("once_more"), does: html`<span class="does">${sign("again")}${said(say.back("once_more"))}</span>` };
}

/** A finished night is ONE press: its moon, and on the foot of the moon what the press does. A night that is not here is none. */
function aNight({ number, isHere, name, under }, reader, say) {
  const words = html`<b>${name(say)}</b><span>${under(say)}</span>`;
  if (!isHere) return html`<li data-key="${number}"><i class="its-moon">${moonToCome()}</i>${words}</li>`;
  const { press, word, does } = pressOf(reader, say);
  const label = say.back("label.again", { night: name(say), part: under(say), press: word });
  return html`<li data-key="${number}"><button type="button" class="its-moon" data-press="${press}" aria-label="${label}">${moonRead(number)}<i class="was-read">${sign("done")}</i>${does}</button>${words}</li>`;
}

const nights = (reader, say) => html`<ul class="nights" aria-label="${say.back("label.nights")}" data-key="nights">${NIGHTS.map((one) => aNight(one, reader, say))}</ul>`;

/** One at most; the same press takes it off. */
function times({ hour }, say) {
  const one = (which) => html`<button type="button" data-press="suits" data-value="${which}" data-key="${which}" aria-pressed="${String(hour.which === which)}">${
    hour.which === which ? html`<i class="chosen">${sign("done")}</i>` : timeSign(which)}<span class="word-on">${say.back("hours")[which]}</span></button>`;
  return html`<div class="times" data-one role="group" aria-label="${say.back("when")}" data-key="hours">${HOURS.map(one)}</div>`;
}

export function home(reader, say, app) {
  const share = shareKept(reader, say, "main");
  return frame({
    kind: "home",
    crown: crown({ row: top(reader, say, app), more: head(reader, say) }),
    field: field(nights(reader, say)),
    wall: html`<h2 data-key="when">${say.back("when")}</h2>${times(reader, say)}<p class="waits" data-key="waits">${say.back("waits")}</p>${notice(reader, say)}${share && foot(share)}`,
    tabs: places(reader.cards, say, "book"),
  });
}
