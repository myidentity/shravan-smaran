// The milestones of the open book as a plain list, over "Where were we?": behind the name of the one she is in, for whoever wants an earlier one again. What a press on each does is what it does on the first
// screen of whoever has finished one (`pressOf`), and that list has moons; this one has names. It stands there only as long as she looks at it (`reader.aside`), and the server is told of nothing.

import { pressOf, whatIsToCome } from "../../back/screens.js";
import { html } from "../../html.js";
import { nightName } from "../../night.js";
import { draw } from "../parts.js";
import { back } from "./aside.js";
import { book, crown, field, frame, minutesLeft, partName } from "./frame.js";

/** All of the row is the press: its name, what the book calls it and what is left of it, and at the end what the press does. The one she is in has the light. */
function aMilestone(row, reader, say) {
  const { press, value, sign, word, time } = pressOf(row, reader, say), isHers = row === reader.open;
  const name = nightName(say, row.number), part = partName({ open: row, language: reader.language }, say);
  const left = isHers ? minutesLeft(reader, say) : time; // the same as on the screen she comes from
  const label = [say.back("label.again", { night: name, part, press: word }), left].filter(Boolean).join(" ");
  const does = [html`<span class="word-on">${word}</span>`, draw("sign", sign)];
  return html`<li data-key="${row.number}"><button type="button" data-press="${press}" ${value && html`data-value="${value}"`} ${isHers && html`aria-current="true"`} aria-label="${label}"><span class="which"><b>${name}</b><span>${part}</span>${
    left && html`<span class="left">${left}</span>`}</span><span class="then">${sign === "play" ? does : does.reverse()}</span></button></li>`;
}

export function milestones(reader, say, app) {
  const later = whatIsToCome(reader, say);
  return frame({
    kind: "one-book milestones",
    crown: crown({ row: back(say) }),
    field: field(draw("view", "low", "bare")),
    wall: html`${book(say, app, "")}<h1 data-key="name" data-head tabindex="-1">${say.back("label.nights")}</h1><ul data-key="all">${reader.rows.map((row) => aMilestone(row, reader, say))}${
      later && html`<li class="to-come" data-key="${later.number}"><b>${nightName(say, later.number)}</b>&#32;<span>${later.says}</span></li>`}</ul>`,
  });
}
