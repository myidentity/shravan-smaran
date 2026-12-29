// What each button does for whoever reads alone. What must happen in the tap itself (the sound, the microphone) stands before
// any await. `value` is what the button carries.

import { PRESSES as OF_COMING_BACK } from "../back/presses.js";
import { PRESSES as OF_THE_CARDS } from "../cards/presses.js";
import { changeOver, clubAddress } from "../keep.js";
import { PRESSES as OF_WHAT_SHE_KEPT } from "../kept/presses.js";
import { PRESSES as OF_THE_SHELF } from "../shelf/presses.js";
import { goToTheLetters } from "../letters/read/her_book.js";
import { PRESSES as OF_WHAT_STANDS_OVER } from "./aside.js";
import { done, field, isTypedOnly, no, onceMore } from "./question.js";

export const PRESSES = {
  ...OF_THE_CARDS,
  ...OF_COMING_BACK,
  ...OF_WHAT_SHE_KEPT,
  ...OF_THE_SHELF,
  ...OF_WHAT_STANDS_OVER,

  // The places at the foot: from any of them to any other. From under an answer at the end of a milestone (`not_yet.js`) too, where her microphone may still be open
  shelf: (reader) => (outOfTheQuestion(reader), reader.cards.close(), reader.shelf.open()),
  cards: (reader) => (outOfTheQuestion(reader), reader.shelf.close(), OF_THE_CARDS.cards(reader)),
  book: (reader) => (reader.shelf.close(), OF_THE_CARDS.book(reader)),

  club: () => location.assign(clubAddress()),
  to_her_club: () => location.assign(clubAddress()),
  to_letters: (reader, night) => (outOfTheQuestion(reader), goToTheLetters(night)),
  not_you: () => (changeOver(), location.reload()), // as whoever opens this phone's own book

  // Two books
  /** A book on the shelf that can be read: its own first screen, also from the end of one, where the shelf can be opened too. */
  open_book(reader, id) {
    if (reader.place !== "door") PRESSES.leave(reader); // another one is opened from there alone
    const isAnother = turnTo(reader, id);
    if (isAnother && reader.you) reader.tell("open_book", { book: id });
    reader.follow();
  },

  /** Straight into it, by ear or by eye as she read last. Whoever has never read here chooses that on its first screen. Where she stands at the end of a night, and the next one waits, that is
   * where it goes on; of a book of which this page knows only that she is inside it, the server says that first. */
  async read_book(reader, id) {
    if (!reader.you?.way) return PRESSES.open_book(reader, id);
    const isAnother = turnTo(reader, id), other = reader.after;
    close(reader);
    if (other) reader.turnTo(other);
    into(reader, reader.way);
    await reader.tell("go_on", { way: reader.way, ...(isAnother ? { book: id } : {}), ...of(other) });
    reader.bring();
  },

  // The first screen
  language(reader, code) {
    reader.change({ language: code });
    if (reader.you) reader.tell("language", { code });
  },

  /** A way in: the first time it makes her a person. */
  async begin(reader, way) {
    if (reader.you) return goOn(reader, way);
    if (reader.night) reader.beginAt(reader.night.first);
    into(reader, way);
    const why = await reader.tell("begin", { code: reader.language, way, ...reader.books.beside });
    if (!why || why === "here") return;
    reader.quiet();
    reader.change({ place: "door", way: null, line: null, furthest: null, question: null, notice: SAYS[why] ?? "one_moment" });
  },

  /** From the beginning: of the night she has open, or of another one by its number. */
  restart(reader, number) {
    const other = another(reader, number);
    close(reader);
    if (other) reader.turnTo(other, other.first);
    else reader.line = reader.night.first;
    reader.anew = true;
    into(reader, reader.way);
    if (reader.way === "eye") Object.assign(reader, { opening: reader.line, pageFrom: null, last: null, listened: null });
    reader.tell("restart", { way: reader.way, ...of(other) });
  },

  leave(reader) {
    reader.quiet();
    Object.assign(reader, { place: "door", question: null });
    reader.tell("leave");
  },

  enough: (reader) => PRESSES.leave(reader),

  // The book
  /** "And then?" in the night she has open; "Begin", and "And then?" of another one, by its number. */
  go_on: (reader, number) => goOn(reader, reader.way, another(reader, number)),
  pause: (reader) => (reader.place === "ended" ? reader.draw() : reader.pause()), // between two nights the end stands there then: the press has stopped what was to come
  again: (reader) => reader.read(reader.line),

  listen(reader) {
    reader.book.start();
    reader.change({ held: false });
  },

  // Changing over
  read: (reader) => goOn(reader, "eye"),
  listen_on: (reader) => goOn(reader, "ear"),

  /** While she is listened to she asks anew: how far a question may be told is read once, at its press, and the server takes this one from the text alone. */
  read_far(reader) {
    if (!reader.ahead) return; // she has gone back meanwhile, and what stands there has counted
    const isAsking = reader.place === "asking";
    if (isAsking) reader.talk.stop();
    reader.hasReadThisFar();
    if (isAsking) reader.talk.start();
  },

  // A question
  /** She speaks, however she reads, and to type is a press beside it. By eye nobody loses the field: it stands there at once where no line is there that could hear her. */
  ask(reader) {
    if (reader.over === "all") return reader.change({ notice: "over_all" });
    if (reader.way === "eye" && reader.server.isDark) return PRESSES.type(reader);
    return PRESSES.speak(reader);
  },

  /** When talking is used up it opens no microphone: by eye the field stands there, with that over it. Nor does it in a book that is asked in writing only: there the field stands by ear too. */
  speak(reader) {
    if (isTypedOnly(reader)) return writes(reader);
    if (reader.over !== "talk") return void reader.talk.start();
    if (reader.way === "eye") return PRESSES.type(reader);
    if (reader.place === "reading") reader.pause();
    reader.change({ question: no("over_talk") });
  },

  type(reader) {
    reader.said.stop();
    if (reader.place === "asking") return void reader.talk.leave(field());
    reader.talk.close();
    reader.change({ question: field() });
    reader.talk.call.prepare();
  },

  send(reader) {
    if (reader.question.text.trim()) reader.write(reader.question);
  },

  done(reader) {
    const { question, talk } = reader;
    if (question.ask) talk.call.tell({ t: "done", ask: question.ask });
    reader.change({ question: { ...question, ...done(question, Date.now()) } });
  },

  /** No answer for long: the same question once more. */
  retry(reader) {
    const { question, talk } = reader;
    reader.change({ question: onceMore(question, Date.now()) });
    if (question.how === "typed") return void reader.send();
    talk.call.tell(question.q === null ? { t: "done", ask: question.ask } : { t: "retry", q: question.q });
  },

  hear_it: (reader) => reader.said.play(reader.question.sound),
  mic_off: (reader) => reader.talk.silence(),

  /** Out of a question, without going on: the stopped book, or the text. */
  back(reader) {
    if (reader.place === "asking") return void reader.talk.stop();
    if (reader.way === "eye" && reader.question?.phase === "answer") return goOn(reader, "eye");
    close(reader);
    if (reader.place === "ended") return standsAtTheEnd(reader);
    reader.draw();
  },
};

const SAYS = { people: "one_moment", people_today: "come_tomorrow" };

/** Off the shelf, and with this book open. Says whether it is another than before. */
function turnTo(reader, id) {
  reader.books.first ??= reader.shelf.told?.books[0]?.id ?? null;
  reader.shelf.close();
  reader.cards.close();
  return reader.books.turnTo(id);
}

/** From under an answer to another place: the question is over, as after "Back". */
function outOfTheQuestion(reader) {
  if (reader.question) PRESSES.back(reader);
}

/** The book stands still behind the field. */
function writes(reader) {
  if (reader.place === "reading") reader.pause();
  PRESSES.type(reader);
}

/** Whatever belongs to a question is over. */
function close(reader) {
  reader.said.stop();
  reader.talk.close();
  reader.question = null;
}

/** Into the book, by ear or by eye. The sound begins, or ends, in this same tap. */
function into(reader, way) {
  const { place: from, way: before } = reader;
  Object.assign(reader, { way, place: way === "ear" ? "reading" : "text", told: null });
  if (way !== before || from === "door") reader.ahead = null;
  if (way === "ear") {
    reader.talk.call.prepare();
    reader.talk.call.voices.wake();
    return reader.read(reader.line);
  }
  reader.book.stop();
  if (before === "ear" && reader.reached >= reader.line) reader.listened = reader.line; // who has heard nothing of it yet listened up to nowhere
  if (before !== "eye" || from === "door") Object.assign(reader, { opening: reader.line, pageFrom: null, reachedNow: null, last: null }); // else it opens where it stood
}

/** The row of the night with this number (as a button carries it), if it is not the one she has open. */
const another = ({ rows, open }, number) => (number === undefined ? null : rows.find((row) => row.number === Number(number) && row.number !== open.number) ?? null);
const of = (row) => (row ? { night: row.number } : {});

/** The end itself, without a line once more. The server had her at a question. */
function standsAtTheEnd(reader) {
  reader.place = "ended";
  reader.draw();
  reader.bring();
}

/** "And then?", and changing over. `other`: the row of another night, which she opens with this press. */
function goOn(reader, way, other = null) {
  const { place, line, isAfterTheLastLine } = reader;
  close(reader);
  if (isAfterTheLastLine && way === "ear" && !other) return standsAtTheEnd(reader); // there is nothing after it
  if (other) reader.turnTo(other);
  into(reader, way);
  reader.tell("go_on", { way, ...(place === "reading" ? { line } : {}), ...of(other) });
}
