// What stands under Cards when no card does: all done, not today, none yet, no connection.

import { book, button, crown, field, foot, frame, lean, seeking } from "../alone/screens/frame.js";
import { draw } from "../alone/parts.js";
import { html } from "../html.js";
import { nightName } from "../night.js";
import { scene } from "./drawings.js";
import { places } from "./foot.js";

// Where the small cards hang: how far across, how far down, how slowly they swing. The one in the middle comes last.
const THREE = ["--at:19%;--low:76px;--slow:3.4s", "--at:51%;--low:118px;--slow:2.9s", "--at:82%;--low:62px;--slow:3.8s"];
const TWO = ["--at:33%;--low:56px;--slow:4.6s", "--at:68%;--low:82px;--slow:5.2s"];
const ONE = ["--at:51%;--low:96px;--slow:3.4s"];
const TO_COME = ["--at:19%;--low:70px;--drop:0;--slow:3.4s", "--at:51%;--low:100px;--drop:0;--slow:2.9s", "--at:82%;--low:58px;--drop:0;--slow:3.8s"]; // on a high phone no lower: what is said over them has two rows more

const tree = (small) => html`<ul class="in-tree" aria-hidden="true" data-key="tree">${small}</ul>`;
const pictures = (cards, lit) => tree(cards.map(({ drawing, book }, k) => html`<li style="${[ONE, TWO, THREE][cards.length - 1][k]}">${scene(drawing, lit, book)}</li>`));
const kept = (places) => tree(places.map((at) => html`<li class="to-come" style="${at}"></li>`));
/** They sleep in the tree. Always the same two: nobody can tell how many wait. */
const asleep = () => pictures([{ drawing: "bird" }, { drawing: "lamp" }], false);

function resting({ cards, say, app, head, under = null, small, person, at, wall }) {
  return frame({
    kind: "sunny resting",
    crown: crown({ more: html`<div class="promise-box" data-key="head"><h1>${head}</h1>${under && html`<p>${under}</p>`}</div>` }),
    field: field(html`${draw("view", "low", "bare")}${small}`),
    wall: html`${lean(person, `${at};--wide:min(176px, 22dvh)`)}${wall ?? html`${book(say, app, "--wide:min(118px, 15dvh);right:34px")}${
      foot(button({ press: "back_to_it", sign: "book", word: say.cards("back_to_book"), kind: "main" }))}`}`,
    tabs: places(cards, say, "cards"),
  });
}

/** Nothing is behind the last card any more: those of today hang there with their lights on. */
export function done(cards, say, app, who) {
  const { next } = cards.told;
  const under = next === 1 ? say.cards("next_tomorrow") : next && say.cards("next_in", { n: next });
  const small = cards.pictures.length ? pictures(cards.pictures, true) : asleep();
  return resting({ cards, say, app, head: say.cards("all_done"), under, small, person: who("up"), at: "left:42px;--tilt:8deg" });
}

export function notToday(cards, say, app, who) {
  const [head, under] = say.cards("tomorrow_then");
  return resting({ cards, say, app, head, under, small: asleep(), person: who("waves"), at: "left:24px;--tilt:-3deg" });
}

/** The first night is not over: their places are kept. */
export const noneYet = (cards, say, app, who) =>
  resting({ cards, say, app, head: say.cards("none_yet", { night: nightName(say) }), under: say.cards("what_one_is"), small: kept(TO_COME), person: who("up", "chin"), at: "left:42px;--tilt:3deg" });

/** The cards cannot be fetched. */
export function away(cards, say, app, who) {
  const [head, under] = say.cards("no_connection");
  const wall = html`${cards.isAwaited && seeking(say)}${foot(button({ press: "try_again", sign: "again", word: say.cards("try_again"), kind: "main" }))}`;
  return resting({ cards, say, app, head, under, small: kept(TWO), person: who("up", "chin"), at: "left:42px;--tilt:3deg", wall });
}
