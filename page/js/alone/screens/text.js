// The whole text, to be read by herself, with the pictures in it like plates in a book; and an answer that stands under it.

import { html } from "../../html.js";
import { toTheLetters } from "../../letters/read/her_book.js";
import { plateAt } from "../plates.js";
import { along, back, button, foot, isDark, minutesLeft, nightOf, notice, pair, partName, seeking, shareKept, toTheShelf, ways } from "./frame.js";
import { told, under } from "./question.js";
import { paper } from "./sheet.js";

/** Each line of the book is a paragraph with its number: what stands on the screen is measured by them (eyes.js). A picture stands once, right after its line. */
function page(reader, say) {
  const { night, listened } = reader;
  const lines = [];
  for (let n = night?.first; n <= night?.last; n++) {
    lines.push(html`<p data-key="${n}" data-line="${n}" ${n === listened && html`class="kept"`}>${night.text(n)}${
      n === listened && html`<small>${say("listened_so_far")}</small>`}</p>${plateAt(night, n)}`);
  }
  return html`<article class="page" tabindex="0" aria-label="${partName(reader, say)}" data-key="page"><p class="running" data-key="running">${partName(reader, say)}</p>
    <div class="text">${lines}</div>${night && end(reader, say)}</article>`;
}

/** That the night is over, and that the book is still here. */
const itsEnd = (reader, say) => say("the_end", { night: nightOf(reader, say) });

/** The end is simply under the text. When it leads on from there, the wall says that the night is over. */
const end = (reader, say) => html`<footer class="end">${!leadsOn(reader, say) && html`<h2>${itsEnd(reader, say)[0]}</h2>`}<p class="here">${itsEnd(reader, say)[1]}</p>${
  button({ press: "restart", word: say("from_beginning"), kind: "plain" })}</footer>`;

export const readFar = (reader, say, kind = "plain") => reader.ahead && button({ press: "read_far", sign: "done", word: say("read_so_far"), kind });

/** "I have read this far" in one row with the main press. In a pair the main press is another button than the one that widens under her finger when she has
 * pressed the first: a finger that lands twice does not ask or send (guard.js). */
export const besideReadFar = (reader, say, main, kind) => (reader.ahead ? pair(readFar(reader, say, kind), main) : main);

/** Cards have come, or her club writes, or it is another book than the first and the shelf waits, or she has finished the night and has something of it to share. */
const leadsOn = (reader, say) => reader.cards.any.today || toTheLetters(reader.cards, say) !== null || Boolean(say.of) || Boolean(reader.hasFinished && reader.cards.any.has);

/** The last line stands before her eyes, and it leads on from there. */
function over(reader, say) {
  const { cards } = reader;
  const onward = toTheLetters(cards, say) || toTheShelf(say);
  const share = shareKept(reader, say);
  const see = cards.any.today && button({ press: "cards", sign: "cards", word: say.cards("see"), kind: onward ? "plain" : "main" });
  return html`<h1 data-key="over">${itsEnd(reader, say)[0]}</h1>${foot(...(share ? [see ? pair(share, see) : share, onward] : [onward && see ? pair(see, onward) : onward || see]))}`;
}

/** "Ask the book" is the main press. Only where her club writes and she has jumped to the last line it is "I have read this far": the letters stand behind it. */
function onward(reader, say) {
  const leads = reader.ahead && reader.isAtTheLastLine && toTheLetters(reader.cards, say);
  return foot(besideReadFar(reader, say, button({ press: "ask", sign: "mic", word: say("ask"), kind: leads ? "plain" : "main" }), leads ? "main" : "plain"));
}

export const text = (reader, say) => paper({
  kind: reader.isAtTheLastLine ? "paged at-the-last-line" : "paged", // what it is for: eyes.js
  row: html`${back(say, "leave")}${ways(reader, say)}`,
  field: page(reader, say),
  wall: reader.isAtTheEnd && leadsOn(reader, say) ? over(reader, say) : html`<div class="progress" data-key="progress">${along(reader)}${isDark(reader) ? seeking(say) : html`<span data-key="left">${minutesLeft(reader, say)}</span>`}</div>
    ${notice(reader, say, { dark: false })}
    ${onward(reader, say)}`,
});

/** By eye the answer stands under the text, and the text stays where it was. */
export const asked = (reader, say) => paper({
  kind: "paged",
  row: back(say, "back"),
  field: page(reader, say),
  wall: html`${told(reader, say)}${notice(reader, say)}${foot(readFar(reader, say, "quiet"), ...under(say))}`,
});
