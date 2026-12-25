// Which screen it is. One function for each; the first that fits is drawn.

import { ended, listening, stopped } from "./screens/book.js";
import { again, awaited, first } from "./screens/first.js";
import { answered, listens, noMicrophone, over, thinks, typing } from "./screens/question.js";
import { asked, text } from "./screens/text.js";

const IN_THE_BOOK = { reading: listening, paused: stopped, ended, text };
const PHASES = { field: typing, sending: typing, listening: listens, thinking: thinks, answer: answered };

export const screen = (reader, say, app) => pick(reader)(reader, say, app);

function pick(reader) {
  const { place, question, way } = reader;
  if (reader.isAwaited || (place === "door" && reader.you && !reader.night)) return awaited;
  if (place === "door") return reader.hasBegun ? again : first;
  if (question?.how === "mic") return noMicrophone;
  if (question?.how === "no") return over;
  if (question?.phase === "answer" && way === "eye") return asked;
  return question ? PHASES[question.phase] : IN_THE_BOOK[place];
}
