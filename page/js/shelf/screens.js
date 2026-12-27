// The screens of the shelf of books: all of it, with the place where one says what one is in the mood for; what comes of that; and the small sheet of a book that is not here.

import { draw } from "../alone/parts.js";
import { button, crown, field, foot, frame, isDark, seeking } from "../alone/screens/frame.js";
import { moonOf } from "../back/drawings.js";
import { places } from "../cards/foot.js";
import { html } from "../html.js";
import { standing } from "./covers.js";
import { LETTERS } from "./model.js";
import { canRecord } from "./recording.js";

export function screen(reader, say) {
  const { shelf } = reader;
  if (shelf.missed) return didNotCome(reader, say);
  if (!shelf.told) return whole(reader, say, isDark(reader) && seeking(say), null);
  if (shelf.one) return sheet(shelf.one, reader, say);
  return PHASES[shelf.phase](reader, say);
}

// ---- the books on their boards

const coverOf = ({ id, name, writer }, { language }) => standing(id, { title: name, writer, language });
const written = ({ language }, say) => say.shelf("written_in", { language });
/** How it is with a book, by what the server says and by nothing else. */
const here = ({ nights }, say) => (nights === 1 ? say.shelf("night") : nights ? say.shelf("nights", { n: nights }) : say.back("not_here_yet"));
/** How far she is in a book, by the signs of the first screen: a moon that waxes on its cover, and the tick in its lamp once she has come to the end of what is here. Null where there is nothing to
 * tell apart: she has not begun it, or it is the only one that can be read. */
function stageIn({ id }, { shelf, books }) {
  const stage = isOneOfMany(shelf) ? books.stageOf(id) : null;
  return stage === "not_begun" ? null : stage;
}
/** The same for whoever has the screen read out. */
const STAGES = { inside: (say) => say.shelf("label.inside"), finished: (say) => say.shelf("label.finished") };
const isOneOfMany = ({ told }) => told.books.filter(({ nights }) => nights).length > 1;
const under = (book, say) => html`<span class="written">${written(book, say)}</span><span class="${book.nights ? "how-much" : "waits-for"}">${here(book, say)}</span>`;
const lamp = (book, reader) => book.nights && (stageIn(book, reader) === "finished" ? html`<i class="lamp-on read">${draw("sign", "done")}</i>`
  : html`<i class="lamp-on">${draw("sign", "play")}</i>${stageIn(book, reader) === "inside" && html`<i class="how-far">${moonOf(1, "inside")}</i>`}`);

/** A book and all that is said of it, as one press. One that can be read leads to its own first screen, any other to its small sheet. */
function press(book, reader, say, inside, { why = null, beside = null } = {}) {
  const stage = stageIn(book, reader);
  const said = [book.name, book.writer, why, written(book, say), here(book, say), STAGES[stage]?.(say)].filter(Boolean).map((one) => one.replace(/[.\s]+$/, "")).join(". ");
  return html`<li data-key="${book.id}"><button type="button" class="its-book" data-press="${book.nights ? "open_book" : "one_book"}" data-value="${book.id}" aria-label="${said}">${inside}</button>${beside}</li>`;
}

const boards = (reader, say) => html`<ul class="books" aria-label="${say.shelf("label.books")}" data-key="books">${reader.shelf.told.books.map((book) =>
  press(book, reader, say, html`${coverOf(book, reader)}${lamp(book, reader)}<span class="word-on">${under(book, say)}</span>`))}</ul>`;

// ---- the place where one asks

const arrow = (say, does) => button({ press: does, sign: "back", label: say("label.back"), kind: "round" });
const title = (words) => html`<h1 tabindex="-1" data-head data-key="head">${words}</h1>`;
const sentence = (words, more = null) => html`<p class="told-you" role="status" tabindex="-1" data-head data-key="told"><span>${words}</span>${more && html`<span>${more}</span>`}</p>`;
const examples = ({ shelf }) => html`<div class="examples" data-key="examples">${shelf.told.examples.map((one, k) => button({ press: "example", value: k + 1, word: one, kind: "" }))}</div>`;

/** Her words are put into the field by the page (`page.js`): a drawing never touches them. */
function asks({ shelf }, say) {
  const isBusy = shelf.phase === "looks", off = html`aria-disabled="true"`;
  return html`<div class="mood" data-key="mood"><textarea rows="1" maxlength="${LETTERS}" enterkeyhint="send" aria-label="${say.shelf("mood")}" ${isBusy && html`readonly`}></textarea>${
    canRecord() && html`<button type="button" class="mic" data-press="speak_shelf" aria-label="${say("label.speak")}" ${isBusy && off}>${draw("sign", "mic")}</button>`}<button type="button" class="sends" data-press="ask_shelf" aria-label="${
    say.shelf("ask")}" ${(isBusy || !shelf.words.trim()) && off}>${draw("sign", "send")}</button></div>`;
}

/** All of it is moved by the finger, the tree's edge stays at the top. `head` stands in the tree, `below` under it. */
const whole = (reader, say, head, below) => html`<main class="phone on-shelf"><div class="rolls" data-key="rolls"><header class="crown" data-key="crown">${head}</header><div class="bough" data-key="bough">${
  draw("edge")}</div>${below}</div>${places(reader.cards, say, "shelf")}</main>`;

/** Out of whatever came of an asking: the arrow, and one press in words. */
const out = (say, does) => html`<div class="row" data-key="row">${arrow(say, "whole_shelf")}<div class="choice" data-key="does">${button(does)}</div></div>`;

function all(reader, say) {
  if (!reader.shelf.canBeAsked) return whole(reader, say, title(say.shelf("whole")), boards(reader, say));
  return whole(reader, say, html`${title(say.shelf("mood"))}${asks(reader, say)}${examples(reader)}`, boards(reader, say));
}

const didNotCome = (reader, say) => whole(reader, say, html`${sentence(say.shelf("did_not_come"))}<div class="choice" data-key="does">${button({ press: "shelf_again", sign: "again", word: say.cards("try_again") })}</div>`, null);

/** She is heard where she would have typed. Until the phone has opened her microphone nothing says that she is. */
function hears(reader, say) {
  const { state, phoneAsks } = reader.shelf.mic, isOpen = state === "open";
  const words = isOpen ? say("hears_you") : phoneAsks && say("press_allow");
  const bar = html`<div class="mood is-heard ${!isOpen && "not-yet"}" data-key="hears" role="status"><span class="open-now">${draw("sign", "mic")}</span><span class="says">${words}</span>${
    button({ press: "done_speaking", sign: "done", word: say("done"), kind: "done-now", off: !isOpen })}</div>`;
  return whole(reader, say, html`<div class="row" data-key="row">${arrow(say, "whole_shelf")}${title(say.shelf("mood"))}</div>${bar}${examples(reader)}`, boards(reader, say));
}

const looks = (reader, say) => whole(reader, say, html`${out(say, { press: "whole_shelf", sign: "stop", word: say("stop") })}${asks(reader, say)}<p class="told-you looks" role="status" tabindex="-1" data-head data-key="told">${
  draw("voiceOf", "thinks")}<span>${say.shelf("looks")}</span></p>`, boards(reader, say));

/** Straight into a book that was found: "Begin", or "And then?" where she is inside it. Not where she has come to its end, and not where one alone can be read, which has its presses at "Book". */
function straight(book, reader, say) {
  const stage = stageIn(book, reader);
  if (!book.nights || !isOneOfMany(reader.shelf) || stage === "finished") return null;
  const word = stage === "inside" ? say("and_then") : say.back("begin");
  return button({ press: "read_book", value: book.id, word, label: `${book.name}. ${word}`, kind: "begins" });
}

/** Up to three, each with what speaks for it. */
function found(reader, say) {
  const one = ({ book, why }) => press(book, reader, say, html`<span class="stands-there">${coverOf(book, reader)}${lamp(book, reader)}</span><span class="why word-on"><span class="reason">${why}</span>${under(book, say)}</span>`,
    { why, beside: straight(book, reader, say) });
  return whole(reader, say, html`${out(say, { press: "whole_shelf", word: say.shelf("whole") })}${asks(reader, say)}`, html`<ul class="three-found" aria-label="${say.shelf("label.books")}" data-key="found">${reader.shelf.found.map(one)}</ul>`);
}

/** A sentence over the whole shelf. `does`: the press in words. Where nothing can be asked any more there is no field. */
const says = (words, does) => (reader, say) =>
  whole(reader, say, html`${out(say, does(say, reader.shelf))}${reader.shelf.canBeAsked && asks(reader, say)}${sentence(...[words(say)].flat())}`, boards(reader, say));

const aloud = (say) => (canRecord() ? { press: "speak_shelf", sign: "mic", word: say("label.speak") } : { press: "type_shelf", sign: "pen", word: say("type_instead") });
const nothing = says((say) => say.shelf("nothing"), (say) => ({ press: "ask_anew", word: say("ask_more") }));
const late = says((say) => say.shelf("too_long"), (say, { words }) => (words.trim() ? { press: "ask_shelf", sign: "again", word: say("again") } : aloud(say)));
const enough = says((say) => say.shelf("enough"), (say) => ({ press: "whole_shelf", word: say.shelf("whole") }));
const refused = says((say) => say("mic_is_off"), (say) => ({ press: "type_shelf", sign: "pen", word: say("type_instead") }));
const unheard = says((say) => say("not_heard_you"), aloud);

const PHASES = { whole: all, hears, looks, found, nothing, late, enough, refused, unheard };

// ---- the small sheet of a book that is not here

const sheet = (book, reader, say) => frame({
  kind: "one-book",
  crown: crown({ row: arrow(say, "back_to_shelf") }),
  field: field(draw("view", "low", "bare")),
  wall: html`<div class="stands" data-key="stands">${coverOf(book, reader)}</div><h1 data-key="name">${book.name}</h1><p class="about" data-key="about">${book.says}</p>
    <p class="of-whom" data-key="writer"><b>${book.writer}</b> <span>${book.years}</span></p><p class="of-whom" data-key="written"><span>${written(book, say)}</span> <span>${here(book, say)}</span></p>${
    foot(button({ press: "back_to_shelf", word: say.shelf("back"), kind: "main" }))}`,
});
