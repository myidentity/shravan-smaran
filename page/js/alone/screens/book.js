// The book is read to her, stands still, or has come to its end.

import { html } from "../../html.js";
import { levelOf } from "../fits.js";
import { draw } from "../parts.js";
import { andThen, back, button, crown, field, foot, frame, lean, notice, pair, place, share, ways } from "./frame.js";
import { paper, told, voiceOf } from "./sheet.js";

const row = (reader, say) => html`${back(say, "leave")}${ways(reader, say)}`;
const leans = (reader, how, wide, kind = "") => lean(draw("reader", ...how), `--part:${share(reader)};--wide:${wide}px`, `at ${kind}`);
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

export const stopped = (reader, say) => frame({
  crown: crown({ voice: "wide", still: true, row: row(reader, say) }),
  field: leaf(reader, say),
  wall: html`${leans(reader, [], 118)}${place(reader, say)}${notice(reader, say, { dark: false })}
    ${foot(pair(ask(say), button({ press: "enough", word: say("enough_today"), kind: "quiet" })), andThen(say))}`,
});

/** After the last line. */
export function ended(reader, say) {
  const [over, here] = say("the_end");
  return frame({
    kind: "rosy",
    crown: crown({ voice: "wide", still: true, row: back(say, "leave") }),
    field: field(draw("view", "low", "bare")),
    wall: html`${lean(draw("holding"), "--part:.5;--wide:min(252px, 29dvh)", "at")}<h1 data-key="over">${over}</h1><p class="answer" data-key="here">${here}</p>
      ${notice(reader, say)}
      ${foot(
        pair(button({ press: "read", word: say("read_myself") }), button({ press: "restart", word: say("from_beginning"), kind: "quiet" })),
        ask(say, { lit: false, kind: "main" }),
      )}`,
  });
}
