// The screens of the shelf of books.

import { crown, field, frame, notice } from "../alone/screens/frame.js";
import { top } from "../alone/screens/first.js";
import { places } from "../cards/foot.js";
import { html } from "../html.js";

export function screen(reader, say, app) {
  const { told } = reader.shelf;
  return frame({
    kind: "shelf",
    crown: crown({ row: top(reader, say, app), more: html`<div class="promise-box" data-key="head"><h1>${say.shelf("mood")}</h1></div>` }),
    field: field(html`<ul class="books" data-key="books" aria-label="${say.shelf("label.books")}">${told?.books.map((book) => html`<li data-key="${book.id}"><b>${book.name}</b></li>`)}</ul>`),
    wall: html`${notice(reader, say)}`,
    tabs: places(reader.cards, say, "shelf"),
  });
}
