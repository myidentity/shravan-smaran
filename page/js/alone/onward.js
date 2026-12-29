// What the end of a milestone says of the rest of the book, and where it leads on. Both go by what comes after it (`follows` in model.js): the next one is here, or none is and the book goes on, or it is
// over. While the server has not said which, an end says and does what it always did.

import { html } from "../html.js";
import { toTheLetters } from "../letters/read/her_book.js";
import { moonName, nightName } from "../night.js";
import { button, partName, toTheShelf } from "./screens/frame.js";

const OF_THE_REST = { goes_on: "goes_on", over: "is_over" };

/** One sentence, or null where there is nothing to be said of it. `what`: as `follows`. */
export const ofTheRest = (what, say) => (what in OF_THE_REST ? say.back(OF_THE_REST[what]) : null);

export const seeTheCards = (say, kind) => button({ press: "cards", sign: "cards", word: say.cards("see"), kind });

const minutes = (n, say, one, many) => (n === 1 ? say(one) : say(many, { n }));
/** How long a milestone is, or what is left of one that she has begun. `row`: as `rows` in model.js. */
export const minutesOf = (row, stage, say) => (stage === "inside" ? minutes(row.left ?? row.minutes, say, "minute_left", "minutes_left") : minutes(row.minutes, say, "minute", "minutes"));

/** "Go on to Milestone Two", in the way in which she reads. It opens where it goes on; one that she has read to its end opens at its beginning, as by its own moon on her first screen. */
export function goOnTo(row, reader, say, kind = "main") {
  const how = reader.way === "eye" ? { sign: "book" } : { sign: "play", last: true };
  return button({ press: reader.stageOf(row) === "finished" ? "restart" : "go_on", value: row.number, word: say.back("go_on_to", { night: nightName(say, row.number) }), kind: `${kind} to-the-next`, ...how });
}

/** The row of the milestone after the one that she has open, where it is here. */
const theNext = ({ rows, open, follows }) => (follows === "waits" ? rows[rows.indexOf(open) + 1] : null);

/** What comes next: its name, what the book calls it, and its minutes. Null where nothing does. */
export function comesNext(reader, say) {
  const row = theNext(reader);
  if (!row) return null;
  const what = [moonName(say, row.number), partName({ open: row, language: reader.language }, say)].filter(Boolean).join(", ");
  return say.back("comes_next", { what, minutes: minutesOf(row, reader.stageOf(row), say) });
}

/** Where one milestone goes over into the next: that she has reached the one, what the next is called, and how long it is. No press stands there but the one to her club's letters, where it writes. `stage`: how far she is in the next, where it opens at
 * her place and not at its beginning. */
export function goesOver(row, next, reader, say, stage = null) {
  const about = [partName({ open: next, language: reader.language }, say), minutesOf(next, stage, say)].filter(Boolean).join(" · ");
  const letters = toTheLetters(reader.cards, say, { number: row.number, kind: "plain" });
  return html`<section class="goes-over" data-key="over ${next.number}"><p class="reached">${reachedIt(row, reader, say)}</p>${letters}<h2>${moonName(say, next.number)}</h2><p class="its-name">${about}</p></section>`;
}

/** "You reached Milestone One. Three cards wait under Cards.": every milestone has three, and they wait from the moment at which she has first come to its end until she has turned them. */
export const reachedIt = (row, { cards, reachedNow }, say) =>
  [say.back("finished", { night: nightName(say, row.number) }), cards.any.today && reachedNow === row.number && say.back("cards_wait")].filter(Boolean).join(" ");

/** `main`: the press that leads on, or null; `beside`: what else does, as plain ones. The letters of her club come before everything else; then the next milestone of this book, where it is here; then her
 * cards, where one waits today; then the shelf. */
export function onward(reader, say) {
  const { cards, follows } = reader, letters = toTheLetters(cards, say) || null, next = theNext(reader);
  if (next) return letters ? { main: letters, beside: [goOnTo(next, reader, say, "plain")] } : { main: goOnTo(next, reader, say), beside: [] };
  if (follows === null) return { main: letters ?? (say.of ? toTheShelf(say) : null), beside: [] };
  const today = cards.any.today;
  if (letters) return { main: letters, beside: [today && seeTheCards(say, "plain"), toTheShelf(say, "plain")].filter(Boolean) };
  return today ? { main: seeTheCards(say, "main"), beside: [toTheShelf(say, "plain")] } : { main: toTheShelf(say), beside: [] };
}
