// The book is read to her, stands still, or has come to its end.

import { html } from "../../html.js";
import { pictures } from "../../pictures.js";
import { levelOf } from "../fits.js";
import { comesNext, goesOver, ofTheRest, onward } from "../onward.js";
import { isTypedOnly } from "../question.js";
import { andThen, back, button, field, foot, nightOf, notice, pair, place, shareKept, ways } from "./frame.js";
import { toHerClub } from "./first.js";
import { moment, paper, told, voiceOf } from "./sheet.js";

const ask = (reader, say, more = {}) => button({ press: "ask", word: say("ask"), ...(isTypedOnly(reader) ? { sign: "pen" } : { sign: "mic", lit: true }), ...more });

export function listening(reader, say) {
  const { held, night } = reader;
  const presses = held
    ? foot(button({ press: "listen", sign: "play", word: say("tap_to_listen"), kind: "main big" }))
    : foot(button({ press: "again", sign: "again", word: say("again") }), ask(reader, say), button({ press: "pause", sign: "stop", word: say("stop"), kind: "main" }));
  return paper({
    row: html`${back(say, "leave")}${voiceOf(held || !night ? "stands" : "heard")}${ways(reader, say)}`,
    field: told(reader, "", say),
    wall: html`${place(reader, say)}${notice(reader, say, { dark: false })}${presses}`,
  });
}

/** It stands still: the sentence is still the largest thing on the sheet, and where the one before it stood is said that her place is kept.
 * "Ask the book" stands in a pair, so that it is another button than the one that comes under her finger after "And then?" (guard.js). */
export function stopped(reader, say) {
  const presses = foot(pair(ask(reader, say), button({ press: "enough", word: say("enough_today"), kind: "quiet" })), andThen(say));
  return paper({
    row: html`${back(say, "leave")}${voiceOf("stands")}${ways(reader, say)}`,
    field: kept(reader, say),
    wall: html`${place(reader, say)}${notice(reader, say, { dark: false })}${presses}`,
  });
}

/** The sentence she stopped at, with the one after it where there is room (`told` in sheet.js, with other words above it). */
export function kept(reader, say, below = "") {
  const { night, line, language } = reader;
  const scene = moment(reader, say);
  const [one, two] = say("stopped");
  const key = `kept ${language} ${line} ${innerWidth} ${innerHeight} ${pictures.has(pictures.now)} ${below}`;
  const level = levelOf(key);
  const after = level === 0 && night?.has(line + 1);
  return html`<section class="field words fits-${level}" data-fits="${key}" data-key="field"><p class="place-kept" role="status" data-key="kept"><b>${one}</b> <span>${two}</span></p>
    ${night && html`<p class="now" data-key="${line}" aria-current="true"><b>${night.text(line)}</b></p>`}${after && html`<p class="after" data-key="${line + 1}">${night.text(line + 1)}</p>`}</section>${scene}`;
}

/** After the last line, where the next milestone is heard in a moment: which one she has reached, and what comes. The press that stops the book stops that too. */
export function between(reader, say) {
  const next = reader.turning.next;
  return paper({
    kind: "the-turn",
    row: html`${back(say, "leave")}${voiceOf("stands")}${ways(reader, say)}`,
    field: html`${field(goesOver(reader.open, next, reader, say, reader.stageOf(next)), "asks")}${moment(reader, say)}`,
    wall: html`${place(reader, say)}${notice(reader, say, { dark: false })}${foot(ask(reader, say), button({ press: "pause", sign: "stop", word: say("stop"), kind: "main" }))}`,
  });
}

/** After the last line: its picture stays, and the words stand where the sentence stood. The last press leads on (`onward.js`). */
export function ended(reader, say) {
  const [over, here] = say("the_end", { night: nightOf(reader, say) });
  const { main, beside } = onward(reader, say), share = shareKept(reader, say), rest = ofTheRest(reader.follows, say);
  const question = ask(reader, say, { lit: false, kind: main ? "plain" : "main" });
  const [last, ...before] = [main ?? question, ...(share ? beside : main ? [question, ...beside] : [])];
  return paper({
    kind: "the-end",
    row: html`${back(say, "leave")}${voiceOf("stands")}`,
    field: html`${field(html`<h1 class="headline" data-key="over">${over}</h1><p class="answer ${rest && "of-rest"}" data-key="here">${rest ?? comesNext(reader, say) ?? here}</p>`, "asks")}${moment(reader, say)}`,
    wall: html`${notice(reader, say)}${foot(
      pair(button({ press: "read", word: say("read_myself") }), button({ press: "restart", word: say("from_beginning"), kind: "quiet" })),
      share && main && pair(share, question),
      before.length > 1 ? [pair(...before), last] : before.length ? pair(...before, last) : share && !main ? pair(share, last) : last,
    )}${toHerClub(reader, say)}`,
  });
}
