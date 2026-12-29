// The first screen: what this is, for whoever has never been here, and where she was, for whoever comes back.

import { html } from "../../html.js";
import { clubHere, isShared } from "../../keep.js";
import { NAMES } from "../../languages.js";
import { places } from "../../cards/foot.js";
import { draw } from "../parts.js";
import { levelOf } from "../fits.js";
import { whence } from "./aside.js";
import { book, button, crown, field, foot, frame, goesOn, isDark, lean, minutesLeft, nightOf, notice, pair, partName, seeking, together } from "./frame.js";

const STAY = { en: 3, kn: 2, hi: 2 }; // words at the end of the promise that a row does not break
const SHE = "min(164px, 20dvh)", ITS_COVER = "min(122px, 16.5dvh)";
const ON_A_LOW_PHONE = ["min(164px, calc(32dvh - 106px))", "min(122px, calc(16.6dvh - 18px))"]; // where what the book is has two rows: another book than the first, in Kannada or in Hindi

/** The app's name on two rows. In English each word has beside it what it means. */
function name(reader, say, app) {
  const [one, two] = app.split(" ");
  const means = (key) => reader.language === "en" && !reader.hasBegun && html`&#32;<i>${say(key)}</i>`;
  return html`<p class="name"><span>${one}</span>${means("listen_means")}<br><span>${two}</span>${means("remember_means")}</p>`;
}

const languages = (reader, say) => html`<div class="choice" role="group" aria-label="${say("label.languages")}" data-key="languages">${reader.languages.map(
  (code) => html`<button type="button" data-key="${code}" data-press="language" data-value="${code}" aria-pressed="${String(code === reader.language)}"><span class="own" lang="${code}">${NAMES[code]}</span></button>`,
)}</div>`;

/** On a phone that two read on: the other one's book. */
const notYou = (say) => isShared() && html`<button type="button" class="not-you" data-press="not_you">${say.back("not_you")}</button>`;

export const top = (reader, say, app) => html`${name(reader, say, app)}${notYou(say)}${languages(reader, say)}`;

const minutes = ({ night }, say) => night && (night.minutes() === 1 ? say("minute") : say("minutes", { n: night.minutes() }));

/** The server has not said yet where she was, or the lines of a book have not come. From another book she can go back to the shelf. */
export const awaited = (reader, say, app) => frame({
  kind: "sunny awaited",
  crown: crown({ voice: "open", still: true, row: name(reader, say, app) }),
  field: field(draw("view")),
  wall: html`<p class="meta" data-key="meta">${isDark(reader) && seeking(say)}</p>`,
  tabs: reader.books.hasTurned && places(reader.cards, say, "book"),
});

/** Her club by its name, and the way back to it, wherever she is in the book by herself and nothing is being read. Not over another book than the first: a club has that one. */
export const toHerClub = ({ club }, say) => !say.of && club && say.leadsToClubs && html`<button type="button" class="with-others" data-press="to_her_club" data-key="her-club"><u>${say.starting("to_club", { club: club.name })}</u></button>`;

/** For whoever is in no club: that one can read with others, over the place it leads to. Not over another book than the first, which is the one that is read with others. */
function withOthers(say) {
  if (say.of || clubHere() !== null || !say.leadsToClubs) return null;
  const [others, come] = say.back("with_others");
  return html`<button type="button" class="with-others" data-press="club" data-key="others"><span><b>${others}</b>&#32;<u>${come}</u></span></button>`;
}

export function first(reader, say, app) {
  const [ask, answer] = say("promise");
  const promise = html`${draw("leaves")}<div class="promise-box"><h1 class="promise">${ask}<br>${together(answer, STAY[reader.language])}</h1><p>${say("promise_more")}</p></div>`;
  const [she, its] = say.of && reader.language !== "en" ? ON_A_LOW_PHONE : [SHE, ITS_COVER];
  return frame({
    kind: say.of ? "rosy of-another" : "rosy",
    crown: crown({ voice: "open", row: top(reader, say, app), more: promise }),
    field: field(draw("view")),
    wall: html`${lean(draw("reader", "chin", "closed", "phones"), `left:30px;--wide:${she};--tilt:9deg`)}
      ${book(say, app, `--wide:${its};right:40px`)}
      ${!reader.notice && html`<p class="about" data-key="about">${say("about")}</p>`}
      ${whence(reader.books)}
      <p class="meta" data-key="meta"><b>${nightOf(reader, say)}</b><span>${partName(reader, say)}</span><span>${minutes(reader, say)}</span></p>
      ${notice(reader, say)}
      ${foot(
        button({ press: "begin", value: "eye", sign: "book", word: say("read_myself") }),
        button({ press: "begin", value: "ear", sign: "play", word: say("read_to_me"), kind: "main" }),
      )}${withOthers(say)}${toHerClub(reader, say)}`,
    tabs: places(reader.cards, say, "book"),
  });
}

const SMALLER = ["", "", "smaller", "small", "smallest"]; // by what has had room (fits.js)
/** The last two lines she had come to, in the book's own words: never one after her place. Where both have no room her own stands alone, and then in smaller letters. */
const lastLines = ({ night, line }, level) => (level === 0 ? [line - 1, line] : [line]).filter(night.has).map((n) => html`<p class="own-words ${SMALLER[level]}" data-key="${n}">${night.text(n)}</p>`);

/** The one she is in, by its name. Where an earlier one is hers too the name is a press, which leads to all of them (`milestones.js`). */
function itsName(reader, say) {
  const name = nightOf(reader, say);
  if (reader.rows.length === 1) return html`<b>${name}</b>`;
  return html`<button type="button" class="its-name-leads" data-press="milestones" aria-label="${name}. ${say.back("label.nights")}"><b><u>${name}</u></b>${draw("sign", "next")}</button>`;
}

export function again(reader, say, app) {
  const other = reader.way === "eye" ? ["listen_on", "read_to_me"] : ["read", "read_myself"];
  const key = `again ${reader.language} ${reader.line} ${innerWidth} ${innerHeight}`, level = levelOf(key);
  return frame({
    kind: "sunny in-mid-night",
    crown: crown({ voice: "open", still: true, row: top(reader, say, app) }),
    field: html`<section class="field" data-fits="${key}" data-key="field">${draw("view")}</section>`,
    wall: html`${lean(draw("reader", "waves"), "left:26px;--wide:min(146px, 19dvh);--tilt:-3deg")}
      ${book(say, app, "--wide:112px;right:44px")}
      <h1 data-key="were">${say("where_were_we")}</h1>${lastLines(reader, level)}
      <p class="meta" data-key="meta">${itsName(reader, say)}${isDark(reader) ? seeking(say) : html`<span data-key="left">${minutesLeft(reader, say)}</span>`}</p>
      ${notice(reader, say, { dark: false })}
      ${foot(
        pair(button({ press: other[0], word: say(other[1]) }), button({ press: "restart", word: say("from_beginning"), kind: "quiet" })),
        goesOn(reader, say),
      )}${toHerClub(reader, say)}`,
    tabs: places(reader.cards, say, "book"),
  });
}
