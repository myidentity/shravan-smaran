// Which screen it is. One function for each; the first that fits is drawn.

import { home } from "../back/screens.js";
import { screen as ofACard } from "../cards/screens.js";
import { screen as ofWhatSheKept } from "../kept/screens.js";
import { screen as ofTheShelf } from "../shelf/screens.js";
import { draw } from "./parts.js";
import { ended, listening, stopped } from "./screens/book.js";
import { again, awaited, first } from "./screens/first.js";
import { answered, listens, noMicrophone, over, thinks, typing } from "./screens/question.js";
import { asked, text } from "./screens/text.js";

const IN_THE_BOOK = { reading: listening, paused: stopped, ended, text };
const itsCards = (reader, say, app) => ofACard(reader.cards, say, app, (...how) => draw("reader", ...how));
const PHASES = { field: typing, sending: typing, listening: listens, thinking: thinks, answer: answered };

export const screen = (reader, say, app) => pick(reader)(reader, say, app);

function pick(reader) {
  const { place, question, way } = reader;
  if (reader.isAwaited) return awaited;
  if (reader.share.isOpen) return ofWhatSheKept;
  if (reader.shelf.isOpen) return ofTheShelf;
  if (reader.cards.isOpen) return itsCards;
  if (place === "door" && reader.books.isOpening) return awaited;
  if (place === "door") return reader.isUnderWay ? again : reader.finishedLast ? home : first;
  if (place === "ended" && reader.cards.isAwaited) return listening; // the last line has just been said: what comes now?
  if (question?.how === "mic") return noMicrophone;
  if (question?.how === "no") return over;
  if (question?.phase === "answer" && way === "eye") return asked;
  return question ? PHASES[question.phase] : IN_THE_BOOK[place];
}
