// What the end of a milestone says of the rest of the book, and where it leads on. Both go by what comes after it (`follows` in model.js): the next one is here, or none is and the book goes on, or it is
// over. While the server has not said which, an end says and does what it always did.

import { toTheLetters } from "../letters/read/her_book.js";
import { button, toTheShelf } from "./screens/frame.js";

const OF_THE_REST = { goes_on: "goes_on", over: "is_over" };

/** One sentence, or null where there is nothing to be said of it. `what`: as `follows`. */
export const ofTheRest = (what, say) => (what in OF_THE_REST ? say.back(OF_THE_REST[what]) : null);

export const seeTheCards = (say, kind) => button({ press: "cards", sign: "cards", word: say.cards("see"), kind });

/** `main`: the press that leads on, or null; `beside`: what else does, as plain ones. The letters of her club come before everything else; then her cards, where one waits today; then the shelf. Where the
 * next milestone of another book than the first is here, the way leads to it, over the first screen of that book: an end does not run on by itself. */
export function onward({ cards, follows }, say) {
  const letters = toTheLetters(cards, say) || null;
  if (follows === "waits") return say.of ? { main: button({ press: "leave", sign: "book", word: say.cards("back_to_book"), kind: "main" }), beside: [toTheShelf(say, "plain")] } : { main: letters, beside: [] };
  if (follows === null) return { main: letters ?? (say.of ? toTheShelf(say) : null), beside: [] };
  const today = cards.any.today;
  if (letters) return { main: letters, beside: [today && seeTheCards(say, "plain"), toTheShelf(say, "plain")].filter(Boolean) };
  return today ? { main: seeTheCards(say, "main"), beside: [toTheShelf(say, "plain")] } : { main: toTheShelf(say), beside: [] };
}
