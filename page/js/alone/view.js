// Which screen it is. One function for each; the first that fits is drawn.

import { home } from "../back/screens.js";
import { hears } from "../help.js";
import { html } from "../html.js";
import { screen as ofACard } from "../cards/screens.js";
import { screen as ofWhatSheKept } from "../kept/screens.js";
import { screen as ofTheShelf } from "../shelf/screens.js";
import { isNotYet } from "./not_yet.js";
import { draw } from "./parts.js";
import { between, ended, listening, stopped } from "./screens/book.js";
import { allOfIt, piece } from "./screens/aside.js";
import { again, awaited, first } from "./screens/first.js";
import { milestones } from "./screens/milestones.js";
import { answered, listens, over, thinks, typing } from "./screens/question.js";
import { asked, text } from "./screens/text.js";

const IN_THE_BOOK = { reading: listening, paused: stopped, ended, text };
const itsCards = (reader, say, app) => ofACard(reader.cards, say, app, (...how) => draw("reader", ...how));
const PHASES = { field: typing, sending: typing, listening: listens, thinking: thinks, answer: answered };

const OVER = { comes_from: [first], milestones: [again], piece: [listening, stopped, ended, text] }; // what may stand over a screen (`reader.aside`), and over which

/** What stands over a screen goes when that one does, as at the end, where her cards come. */
export function screen(reader, say, app) {
  const under = pick(reader);
  if (reader.aside && !OVER[reader.aside.what].includes(under)) reader.aside = null;
  const { what, address } = reader.aside ?? {};
  if (what === "milestones") return milestones(reader, say, app);
  if (what === "comes_from" && reader.books.comesFrom) return allOfIt(reader, say, app);
  return what === "piece" ? html`${piece(address, say)}${under(reader, say, app)}` : under(reader, say, app);
}

function pick(reader) {
  const { place, question, way } = reader;
  if (reader.isAwaited) return awaited;
  if (reader.share.isOpen) return ofWhatSheKept;
  if (reader.shelf.isOpen) return ofTheShelf;
  if (reader.cards.isOpen) return itsCards;
  if (place === "door" && reader.books.isOpening) return awaited;
  if (place === "door") return reader.isUnderWay ? again : reader.finishedLast ? home : first;
  if (place === "ended" && reader.turning.next) return between;
  if (place === "ended" && (reader.turning.isOn || reader.cards.isAwaited)) return listening; // the last line has just been said: what comes now?
  if (question?.how === "no") return over;
  if (question?.phase === "answer" && way === "eye") return asked;
  return question ? PHASES[question.phase] : IN_THE_BOOK[place];
}

/** The part of the help that speaks of each screen. A screen that is not here has no way to it: a question that is asked or thought about, and the first moment of the page. */
const HELP = new Map([
  [first, "start"], [again, "lost"], [home, "milestone"], [ended, "milestone"], [between, "listen"], [listening, "listen"], [stopped, "listen"], [text, "read"], [answered, "ask"], [asked, "ask"], [over, "trouble"],
  [itsCards, "cards"], [ofWhatSheKept, "cards"], [ofTheShelf, "shelf"],
]);

export function helpedBy(reader) {
  if (hears(reader.talk.mic)) return null; // that of the shelf closes at the press
  const screen = pick(reader);
  if (screen === listens) return reader.question.waits ? "ask" : null; // while she holds the press nothing leads away
  if (screen === awaited) return reader.books.hasTurned ? "trouble" : null; // the foot stands there already
  return screen === typing ? (reader.question.noMic ? "microphone" : "ask") : HELP.get(screen);
}

/** What came of an asking of the shelf, by its `phase`. */
const OF_THE_SHELF = { refused: "how_allow", nothing: "which_books", enough: "why_over" };

/** What somebody may ask at this moment who does not know their way (`ASKS` in `../help.js`), or null: whoever is here for the first time, whom the microphone, the book or the day has said no, and at the end of a milestone. */
export function lostAt(reader) {
  const { question, shelf, cards } = reader;
  switch (pick(reader)) {
    case first: return reader.you || reader.books.open ? null : "new_here";
    case typing: return question.noMic && "how_allow";
    case over: return question.words === "over_calls" ? "what_now" : "why_over";
    case answered: case asked: return isNotYet(reader) ? "why_not" : null;
    case ended: case text: return "what_milestone"; // where the book goes no further here
    case ofTheShelf: return shelf.one ? "which_books" : shelf.missed ? "what_now" : OF_THE_SHELF[shelf.phase] ?? null;
    case itsCards: return cards.told && !cards.told.finished ? "what_cards" : null;
    default: return null;
  }
}
