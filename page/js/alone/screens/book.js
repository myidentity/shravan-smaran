// The book is read to her, stands still, or has come to its end.

import { html } from "../../html.js";
import { pictures } from "../../pictures.js";
import { levelOf } from "../fits.js";
import { draw } from "../parts.js";
import { andThen, back, button, field, foot, notice, pair, place, ways } from "./frame.js";
import { moment, paper, told, voiceOf } from "./sheet.js";

const ask = (say, more = {}) => button({ press: "ask", sign: "mic", word: say("ask"), lit: true, ...more });

/** The sentence that is being said, large and with a mark of its own; before and after it its neighbours, where there is room. `below`: what
 * stands under it now, when that is not always the same. */
export function words(reader, kind = "with-reader", below = "") {
  const { night, line, language } = reader;
  if (!night) return field("", `words ${kind}`);
  const key = `${language} ${line} ${innerWidth} ${innerHeight} ${below}`;
  const level = levelOf(key);
  const beside = (n, most) => level <= most && night.has(n) && html`<p data-key="${n}">${night.text(n)}</p>`;
  return html`<section class="field words ${kind} fits-${level}" data-fits="${key}" data-key="field">${beside(line - 1, 1)}
    <p class="now" data-key="${line}" aria-current="true"><b>${night.text(line)}</b></p>${beside(line + 1, 0)}</section>`;
}

export function listening(reader, say) {
  const { held } = reader;
  const presses = held
    ? foot(button({ press: "listen", sign: "play", word: say("tap_to_listen"), kind: "main big" }))
    : foot(button({ press: "again", sign: "again", word: say("again") }), ask(say), button({ press: "pause", sign: "stop", word: say("stop"), kind: "main" }));
  return paper({
    row: html`${back(say, "leave")}${voiceOf(held ? "stands" : "heard")}${ways(reader, say)}`,
    field: told(reader),
    wall: html`${place(reader, say)}${notice(reader, say, { dark: false })}${presses}`,
  });
}

/** The line she stopped at, on a leaf of the book. */
export function leaf({ night, line, language }, say, below = "") {
  const key = `stopped ${language} ${line} ${innerWidth} ${innerHeight} ${below}`;
  const [one, two] = say("stopped");
  return html`<section class="field welcome fits-${levelOf(key)}" data-fits="${key}" data-key="field"><h1>${one}<br>${two}</h1>
    <blockquote class="book">${draw("cover")}<div class="leaf"><p>${night?.text(line)}</p></div><i class="ribbon"></i></blockquote></section>`;
}

/** It stands still: the sentence is still the largest thing on the sheet, and where the one before it stood is said that her place is kept.
 * "Ask the book" stands in a pair, so that it is another button than the one that comes under her finger after "And then?" (guard.js). */
export function stopped(reader, say) {
  const presses = foot(pair(ask(say), button({ press: "enough", word: say("enough_today"), kind: "quiet" })), andThen(say));
  return paper({
    row: html`${back(say, "leave")}${voiceOf("stands")}${ways(reader, say)}`,
    field: kept(reader, say),
    wall: html`${place(reader, say)}${notice(reader, say, { dark: false })}${presses}`,
  });
}

/** The sentence she stopped at, with the one after it where there is room (`told` in sheet.js, with other words above it). */
export function kept(reader, say, below = "") {
  const { night, line, language } = reader;
  const scene = moment(reader);
  const [one, two] = say("stopped");
  const key = `kept ${language} ${line} ${innerWidth} ${innerHeight} ${pictures.has(pictures.now)} ${below}`;
  const level = levelOf(key);
  const after = level === 0 && night?.has(line + 1);
  return html`<section class="field words fits-${level}" data-fits="${key}" data-key="field"><p class="place-kept" role="status" data-key="kept"><b>${one}</b> <span>${two}</span></p>
    ${night && html`<p class="now" data-key="${line}" aria-current="true"><b>${night.text(line)}</b></p>`}${after && html`<p class="after" data-key="${line + 1}">${night.text(line + 1)}</p>`}</section>${scene}`;
}

/** After the last line: its picture stays, and the words stand where the sentence stood. */
export function ended(reader, say) {
  const [over, here] = say("the_end");
  return paper({
    kind: "the-end",
    row: html`${back(say, "leave")}${voiceOf("stands")}`,
    field: html`${field(html`<h1 class="headline" data-key="over">${over}</h1><p class="answer" data-key="here">${here}</p>`, "asks")}${moment(reader)}`,
    wall: html`${notice(reader, say)}${foot(
      pair(button({ press: "read", word: say("read_myself") }), button({ press: "restart", word: say("from_beginning"), kind: "quiet" })),
      ask(say, { lit: false, kind: "main" }),
    )}`,
  });
}
