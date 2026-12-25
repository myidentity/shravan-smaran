// The whole text, to be read by herself, and an answer that stands under it.

import { html } from "../../html.js";
import { along, back, button, crown, foot, frame, isDark, lock, minutesLeft, notice, seeking, ways } from "./frame.js";
import { rests, under, writtenAnswer } from "./question.js";

/** Each line of the book is a paragraph with its number: what stands on the screen is measured by them (eyes.js). */
function page(reader, say) {
  const { night, listened } = reader;
  const lines = [];
  for (let n = night?.first; n <= night?.last; n++) {
    lines.push(html`<p data-key="${n}" data-line="${n}" ${n === listened && html`class="kept"`}>${night.text(n)}${
      n === listened && html`<small>${say("listened_so_far")}</small>`}</p>`);
  }
  return html`<article class="page" tabindex="0" aria-label="${say("part")}" data-key="page"><p class="running" data-key="running">${say("part")}</p>
    <div class="text">${lines}</div>${night && end(say)}</article>`;
}

/** The end is simply under the text. */
const end = (say) => html`<footer class="end"><h2>${say("the_end")[0]}</h2><p class="here">${say("the_end")[1]}</p>${
  button({ press: "restart", word: say("from_beginning"), kind: "plain" })}</footer>`;

export const readFar = (reader, say, kind = "plain") => reader.ahead && button({ press: "read_far", sign: "done", word: say("read_so_far"), kind });

export const text = (reader, say) => frame({
  kind: "paged",
  crown: crown({ row: html`${back(say, "leave")}${ways(reader, say)}` }),
  field: page(reader, say),
  wall: html`<div class="progress" data-key="progress">${along(reader)}${isDark(reader) ? seeking(say) : html`<span data-key="left">${minutesLeft(reader, say)}</span>`}</div>
    ${notice(reader, say, { dark: false })}
    ${foot(readFar(reader, say), button({ press: "ask", sign: "mic", word: say("ask"), kind: "main" }))}`,
});

/** By eye the answer stands under the text, and the text stays where it was. */
export const asked = (reader, say) => frame({
  kind: "paged",
  crown: crown({ row: html`${back(say, "back")}${lock(say)}` }),
  field: page(reader, say),
  wall: html`<p class="quoted" data-key="asked">${reader.question.question}</p>${writtenAnswer(reader, say)}${rests(reader, say)}
    ${notice(reader, say)}${foot(readFar(reader, say, "quiet"), ...under(reader, say))}`,
});
