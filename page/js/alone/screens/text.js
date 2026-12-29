// The whole text, to be read by herself, with the pictures in it like plates in a book; and an answer that stands under it.

import { html } from "../../html.js";
import { toTheLetters } from "../../letters/read/her_book.js";
import { isMoreComing, nextOnThePage, onThePage } from "../on_page.js";
import { comesNext, goesOver, ofTheRest, onward, seeTheCards } from "../onward.js";
import { plateAt } from "../plates.js";
import { isTypedOnly } from "../question.js";
import { back, button, foot, isDark, nightOf, notice, pair, partName, seeking, shareKept, ways } from "./frame.js";
import { toHerClub } from "./first.js";
import { told, under } from "./question.js";
import { paper } from "./sheet.js";

/** Each line of the book is a paragraph with its number: what stands on the screen is measured by them (eyes.js). A picture stands once, right after its line. */
function linesOf(night, listened, say) {
  const lines = [];
  for (let n = night.first; n <= night.last; n++) {
    lines.push(html`<p data-key="${n}" data-line="${n}" ${n === listened && html`class="kept"`}>${night.text(n)}${
      n === listened && html`<small>${say("listened_so_far")}</small>`}</p>${plateAt(night, n, say)}`);
  }
  return lines;
}

/** The next night stands under the last line of the one before it, on the same page: the book goes on there by itself. Under all of it is the end, where nothing more is here. */
function page(reader, say) {
  const there = onThePage(reader), called = partName({ open: there[0]?.row ?? reader.open, language: reader.language }, say);
  const text = there.map(({ row, night }, k) => [k > 0 && goesOver(there[k - 1].row, row, reader, say), linesOf(night, reader.listened, say)]);
  return html`<article class="page" tabindex="0" aria-label="${called}" data-key="page"><p class="running" data-key="running">${called}</p>
    <div class="text">${text}</div>${there.length > 0 && !nextOnThePage(reader) && end(reader, say)}</article>`;
}

/** That the night is over, and that the book is still here. */
const itsEnd = (reader, say) => say("the_end", { night: nightOf(reader, say) });

/** The end is simply under the text. While more may be coming there is nothing to be said yet, or it would stand there for a moment. When it leads on from there, the wall says that the night is over, and what is to be said of the rest of the book; what comes next stands here. */
const end = (reader, say) => html`<footer class="end">${!isMoreComing(reader) && atTheEnd(reader, say)}</footer>`;
const atTheEnd = (reader, say) => html`${!leadsOn(reader, say) && html`<h2>${itsEnd(reader, say)[0]}</h2>`}${!ofTheRest(reader.follows, say) && html`<p class="here">${comesNext(reader, say) ?? itsEnd(reader, say)[1]}</p>`}${
  button({ press: "restart", word: say("from_beginning"), kind: "plain" })}`;

export const readFar = (reader, say, kind = "plain") => reader.ahead && button({ press: "read_far", sign: "done", word: say("read_so_far"), kind });

/** "I have read this far" in one row with the main press. In a pair the main press is another button than the one that widens under her finger when she has
 * pressed the first: a finger that lands twice does not ask or send (guard.js). */
export const besideReadFar = (reader, say, main, kind) => (reader.ahead ? pair(readFar(reader, say, kind), main) : main);

/** Cards have come, or something comes after this night (`onward.js`), or she has finished the night and has something of it to share. */
const leadsOn = (reader, say) => reader.cards.any.today || onward(reader, say).main !== null || Boolean(reader.hasFinished && reader.cards.any.has);

/** The last line stands before her eyes, and it leads on from there. */
function over(reader, say) {
  const { follows, cards } = reader, { main, beside } = onward(reader, say), rest = ofTheRest(follows, say);
  const see = !rest && cards.any.today && seeTheCards(say, main ? "plain" : "main"); // where nothing more is here the cards have their place in `onward`
  const [one, two, ...more] = [shareKept(reader, say), ask(reader, say), main && see, ...beside].filter(Boolean), last = main ?? see;
  return html`<h1 data-key="over">${itsEnd(reader, say)[0]}</h1>${rest && html`<p class="of-the-rest" data-key="rest">${rest}</p>`}${
    foot(two ? pair(one, two) : one, last || more.length ? pair(...more, last) : null)}${toHerClub(reader, say)}`;
}

/** At the last line it is what she may want most: "who was on the stairs?" */
const ask = (reader, say, kind = "plain") => button({ press: "ask", sign: isTypedOnly(reader) ? "pen" : "mic", word: say("ask"), kind });

/** "Ask the book" is the main press. Only where her club writes and she has jumped to the last line it is "I have read this far": the letters stand behind it. */
function asks(reader, say) {
  const leads = reader.ahead && reader.isAtTheLastLine && toTheLetters(reader.cards, say);
  return foot(besideReadFar(reader, say, ask(reader, say, leads ? "plain" : "main"), leads ? "main" : "plain"));
}

/** No bar and no minutes under the text: those of the sound say nothing of how somebody reads. That the connection is looked for stands above what else is wrong, and neither hides the other. */
export const text = (reader, say) => paper({
  kind: reader.isAtTheLastLine ? "paged at-the-last-line" : "paged", // what it is for: eyes.js
  row: html`${back(say, "leave")}${ways(reader, say)}`,
  field: page(reader, say),
  wall: reader.isAtTheEnd && !isMoreComing(reader) && leadsOn(reader, say) ? over(reader, say) : html`${isDark(reader) && seeking(say)}
    ${notice(reader, say, { dark: false })}
    ${asks(reader, say)}`,
});

/** By eye the answer stands under the text, and the text stays where it was. */
export const asked = (reader, say) => paper({
  kind: "paged",
  row: back(say, "back"),
  field: page(reader, say),
  wall: html`${told(reader, say)}${notice(reader, say)}${foot(readFar(reader, say, "quiet"), ...under(reader, say))}`,
});
