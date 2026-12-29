// What stands on the page of the text, for whoever reads by eye. The book goes on there by itself: under the last line of a milestone stand the lines of the next one, where that is here, and she scrolls on.
//
// Nothing of a later milestone can stand there before the server has told of it, and that it does only when the one before it is finished. What stands there has not been read by that: her place
// goes over with the first view of it that counts (`sees` in model.js), and an answer goes by her place alone.

import { partIn } from "./numbers.js";

/** [{row, night}], in their order: from the milestone at which the text was opened (`pageFrom`) to the one that she has open, and the next one, where it is here and its lines have come. */
export function onThePage(reader) {
  const { rows, open, night, pageFrom } = reader;
  if (!night) return [];
  const here = rows.indexOf(open), from = rows.findIndex(({ number }) => number === pageFrom);
  if (here === -1) return [{ row: open, night }];
  const there = [];
  for (const row of rows.slice(from === -1 ? here : Math.min(from, here), here + 2)) {
    const its = linesOf(row, reader);
    if (!its) break;
    there.push({ row, night: its });
  }
  return there;
}

const linesOf = ({ number }, { nights, language, books }) => nights.get(language, number, books.open);

/** The row after the one that she has open, or null. */
export const after = ({ rows, open }) => rows[rows.indexOf(open) + 1] ?? null;

/** The next one, where it stands on the page: {row, night}, or null. */
export const nextOnThePage = (reader) => onThePage(reader).find(({ row }) => row === after(reader)) ?? null;

/** She has come to the last line that stands there, and more may be coming: the server has not said yet what is here, or the next lines are on their way. Not when that takes so long that something is
 * wrong: then the end stands there, with the press that goes on. */
export function isMoreComing(reader) {
  const { follows, server, nights, language, books } = reader, next = after(reader);
  if (!next) return follows === null && server.greeted && !server.isDark;
  return !linesOf(next, reader) && !nights.isLate(language, next.number, books.open);
}

/** Of a view what stands in the milestone that she has open, and what in the next one: {own, beyond}, each {first, last} or null. What stands above both is looked back at, and counts for nothing. */
export function cut(view, reader) {
  const next = nextOnThePage(reader);
  return { own: partIn(view, reader.night), beyond: next && partIn(view, next.night), next };
}
