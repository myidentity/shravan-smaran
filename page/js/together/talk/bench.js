// Where everybody sits: two have the wall to themselves, four lean on it side by side, up to twelve stand on steps behind it. While a board
// hangs from the tree there is no room for steps: the front row stays, and of the others the faces.

import { html } from "../../html.js";
import { face, leaning } from "./people.js";

const FEW = 2;
const A_ROW = 4;
const ON_STEPS = 5; // with their names; more than so many listeners stand there with their faces only

const row = (inside, kind = "") => html`<ul class="bench ${kind}" data-key="bench">${inside}</ul>`;
const step = (key, seats, say, how) => seats.length > 0 && html`<div class="riser" data-key="${key}">${row(seats.map((seat) => leaning(seat, say, how)))}</div>`;

/** So few have one row, and each their name in it: a point can go up to it. */
export const inOneRow = (all) => all.length <= A_ROW;

/** `{kind, steps, wall}`: a word for the whole screen, what stands in the field, and the row on the wall. `isClose`: they stand as under a board, though none hangs; `pointsAt`: whose
 * words stand under the row (across.js): right under the names, so there is no word more between. */
export function bench(all, club, say, { looksUp, isClose = false, pointsAt = null }) {
  if (inOneRow(all)) return { kind: all.length <= FEW ? "few" : "", steps: null, wall: row(all.map((seat) => leaning(seat, say, { looksUp, points: seat.id === pointsAt, under: pointsAt === null }))) };
  return looksUp || isClose ? inFront(all, club, say, looksUp) : onSteps(all, say);
}

function onSteps(all, say) {
  const how = { crowd: true, under: false };
  const inside = all.filter((seat) => !seat.away);
  const away = all.filter((seat) => seat.away);
  const more = inside.slice(A_ROW);
  const rows = away.length ? [more] : [more.slice(A_ROW), more.slice(0, A_ROW)];
  return {
    kind: "many",
    steps: html`<div class="risers" data-key="risers">${listeners(away, say)}${rows.map((seats, i) => step(`step ${i}`, seats, say, how))}</div>`,
    wall: row(inside.slice(0, A_ROW).map((seat) => leaning(seat, say, how))),
  };
}

function listeners(away, say) {
  if (!away.length) return null;
  const how = { under: false };
  const inside = away.length > ON_STEPS ? faces(away, say) : row(away.map((seat) => leaning(seat, say, how)));
  return html`<div class="riser listeners" data-key="listeners">${inside}${away.some((seat) => seat.listens) && html`<p>${say("still_listening")}</p>`}</div>`;
}

const faces = (seats, say) => html`<ul class="faces" data-key="faces">${seats.map((seat) => face(seat, say))}</ul>`;

/** In front stay you, whoever asks Svaram, and the two who spoke last: they keep their seats while others say a word. */
function inFront(all, club, say, looksUp) {
  const { asked } = club.discussion.now;
  const spoke = club.call.front.slice(0, A_ROW - 2).map((identity) => Number(identity.replace("p-", "")));
  const isBefore = (seat) => seat.you || (!seat.away && (seat.id === asked || spoke.includes(seat.id)));
  const how = { looksUp, crowd: true };
  return {
    kind: "in-front",
    steps: null,
    wall: html`${row(all.filter(isBefore).map((seat) => leaning(seat, say, how)))}${faces(all.filter((seat) => !isBefore(seat)), say)}`,
  };
}
