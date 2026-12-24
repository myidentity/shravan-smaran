// Where everybody is in the book: twenty-one lines of it, and each person's circle over their own line.

import { html } from "../html.js";
import { sign } from "../signs.js";
import { face, nameOf } from "./parts.js";

const LINES = 20; // from the left end to the right one
const BEFORE = 8; // so many of them behind her
const APART = 17; // per cent: two circles with their names need so much room

const between = (low, value, high) => Math.max(low, Math.min(high, value));

export function ruler(club, say) {
  const { night, line, you, state } = club;
  if (!night) return html`<div class="ruler" data-key="ruler"></div>`;
  const from = between(night.first, line - BEFORE, Math.max(night.first, night.last - LINES));
  const share = (one) => between(0, ((one - from) / LINES) * 100, 100);
  const herself = { ...you, line, at: share(line), paused: club.place !== "reading", word: say("you") };
  const others = state.people
    .filter((one) => one.place !== "room")
    .map((one) => ({ ...one, at: share(one.line), paused: one.place === "paused", word: nameOf(one, say) }));
  const all = spread(herself, others);
  const label = all.map((one) => say(one.paused ? "label.place_paused" : "label.place", { name: one.word, n: one.line })).join(". ");
  return html`<div class="ruler" data-key="ruler" role="img" aria-label="${label}"><div>
    ${ticks(from, night.last, line)}${all.map((one) => place(one, say, one === herself))}</div></div>`;
}

function ticks(from, last, line) {
  const numbers = Array.from({ length: LINES + 1 }, (_, k) => from + k).filter((n) => n <= last);
  return numbers.map((n, k) => html`<i class="${n <= line && "over"} ${n % 5 === 0 && "tall"}" style="--at:${(k / LINES) * 100}%"></i>`);
}

const place = (one, say, isHer) => html`<span class="at ${isHer && "her"}" data-key="at-${one.id}" style="--at:${one.at}%">
  ${face(one, say, 40, one.paused && html`<span class="still">${sign("pause", 16, 3.4)}</span>`)}
  <span class="who">${one.word}</span></span>`;

/** Nobody stands on anybody: she keeps her place, who is ahead of her or beside her moves right, who is behind moves left. */
export function spread(herself, others) {
  const ahead = others.filter((one) => one.line >= herself.line).sort((a, b) => a.line - b.line);
  const behind = others.filter((one) => one.line < herself.line).sort((a, b) => b.line - a.line);
  const placed = [herself];
  let right = herself.at;
  let left = herself.at;
  for (const one of ahead) {
    if (Math.max(one.at, right + APART) > 100) behind.push(one);
    else placed.push({ ...one, at: (right = Math.max(one.at, right + APART)) });
  }
  for (const one of behind) {
    if (Math.min(one.at, left - APART) >= 0) placed.push({ ...one, at: (left = Math.min(one.at, left - APART)) });
  }
  return placed;
}
