// The first screen: what this is, for whoever has never been here, and where she was, for whoever comes back.

import { html } from "../../html.js";
import { NAMES } from "../../languages.js";
import { places } from "../../cards/foot.js";
import { toTheLetters } from "../../letters/read/her_book.js";
import { draw } from "../parts.js";
import { andThen, book, button, crown, field, foot, frame, isDark, lean, minutesLeft, notice, pair, seeking, together } from "./frame.js";

const STAY = { en: 3, kn: 2 }; // words at the end of the promise that a row does not break

/** The app's name on two rows. In English each word has beside it what it means. */
function name(reader, say, app) {
  const [one, two] = app.split(" ");
  const means = (key) => reader.language === "en" && !reader.hasBegun && html`&#32;<i>${say(key)}</i>`;
  return html`<p class="name"><span>${one}</span>${means("listen_means")}<br><span>${two}</span>${means("remember_means")}</p>`;
}

const languages = (reader, say) => html`<div class="choice" role="group" aria-label="${say("label.languages")}" data-key="languages">${reader.languages.map(
  (code) => html`<button type="button" data-key="${code}" data-press="language" data-value="${code}" aria-pressed="${String(code === reader.language)}"><span class="own" lang="${code}">${NAMES[code]}</span></button>`,
)}</div>`;

const top = (reader, say, app) => html`${name(reader, say, app)}${languages(reader, say)}`;

const minutes = ({ night }, say) => night && (night.minutes() === 1 ? say("minute") : say("minutes", { n: night.minutes() }));

/** The server has not said yet where she was. */
export const awaited = (reader, say, app) => frame({
  kind: "sunny awaited",
  crown: crown({ voice: "open", still: true, row: name(reader, say, app) }),
  field: field(draw("view")),
  wall: html`<p class="meta" data-key="meta">${isDark(reader) && seeking(say)}</p>`,
});

export function first(reader, say, app) {
  const [ask, answer] = say("promise");
  const promise = html`${draw("leaves")}<div class="promise-box"><h1 class="promise">${ask}<br>${together(answer, STAY[reader.language])}</h1><p>${say("promise_more")}</p></div>`;
  return frame({
    kind: "rosy",
    crown: crown({ voice: "open", row: top(reader, say, app), more: promise }),
    field: field(draw("view")),
    wall: html`${lean(draw("reader", "chin", "closed", "phones"), "left:30px;--wide:min(164px, 20dvh);--tilt:9deg")}
      ${book(say, app, "--wide:min(122px, 16.5dvh);right:40px")}
      ${!reader.notice && html`<p class="about" data-key="about">${say("about")}</p>`}
      <p class="meta" data-key="meta"><b>${say("night")}</b><span>${say("part")}</span><span>${minutes(reader, say)}</span></p>
      ${notice(reader, say)}
      ${foot(
        button({ press: "begin", value: "eye", sign: "book", word: say("read_myself") }),
        button({ press: "begin", value: "ear", sign: "play", word: say("read_to_me"), kind: "main" }),
      )}`,
    tabs: places(reader.cards, say, "book"),
  });
}

/** She has finished the night and not begun anew: nothing is left to go on with but the cards, and the letters of her club where it writes. */
export function finished(reader, say, app) {
  return frame({
    kind: "sunny",
    crown: crown({ voice: "open", still: true, row: top(reader, say, app) }),
    field: field(draw("view")),
    wall: html`${lean(draw("reader", "closed"), "left:26px;--wide:min(186px, 21dvh);--tilt:5deg")}
      ${book(say, app, "--wide:min(136px, 16dvh);right:34px")}
      <h1 data-key="finished">${say.cards("finished_night")}</h1>
      ${notice(reader, say)}
      ${whatIsLeft(reader, say)}`,
    tabs: places(reader.cards, say, "book"),
  });
}

function whatIsLeft({ cards }, say) {
  const letters = toTheLetters(cards, say);
  const again = (kind) => button({ press: "restart", word: say("from_beginning"), kind });
  const see = (kind) => button({ press: "cards", sign: "cards", word: say.cards("see"), kind });
  if (letters) return foot(cards.any.has ? pair(see("plain"), again("quiet")) : again("plain"), letters);
  return cards.any.has ? foot(again("plain"), see("main")) : foot(again("main"));
}

/** The last two lines she had come to, in the book's own words: never one after her place. */
const lastLines = ({ night, line }) => [line - 1, line].filter(night.has).map((n) => html`<p class="own-words" data-key="${n}">${night.text(n)}</p>`);

export function again(reader, say, app) {
  const other = reader.way === "eye" ? ["listen_on", "read_to_me"] : ["read", "read_myself"];
  return frame({
    kind: "sunny",
    crown: crown({ voice: "open", still: true, row: top(reader, say, app) }),
    field: field(draw("view")),
    wall: html`${lean(draw("reader", "waves"), "left:26px;--wide:min(146px, 19dvh);--tilt:-3deg")}
      ${book(say, app, "--wide:112px;right:44px")}
      <h1 data-key="were">${say("where_were_we")}</h1>${lastLines(reader)}
      <p class="meta" data-key="meta"><b>${say("night")}</b>${isDark(reader) ? seeking(say) : html`<span data-key="left">${minutesLeft(reader, say)}</span>`}</p>
      ${notice(reader, say, { dark: false })}
      ${foot(
        pair(button({ press: other[0], word: say(other[1]) }), button({ press: "restart", word: say("from_beginning"), kind: "quiet" })),
        andThen(say),
      )}`,
    tabs: places(reader.cards, say, "book"),
  });
}
