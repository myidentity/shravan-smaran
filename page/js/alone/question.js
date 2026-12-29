// The question of whoever reads alone, whichever way it is asked. One stands on the page at a time; every step gives a new
// object. `how`: "aloud" (the steps are those of `../asking.js`), "typed", or "no": it cannot be asked today, and `words` say why.

import { done, hear, newQuestion, onceMore } from "../asking.js";

export { done, onceMore };

export const LETTERS = 300;
/** What stands on the page when the server says no, by its reason. */
export const NO = { talk: "over_talk", calls: "over_calls", all: "over_all", busy: "one_moment", people: "one_moment", people_today: "come_tomorrow" };

let turns = 0;
/** `turn` tells one press from the next, before the server has given it a number. */
export const aloud = () => ({ how: "aloud", turn: ++turns, kind: null, book: null, sound: null, ...newQuestion() });

/** Before she holds the press, and between two holds: no microphone is open and nobody hears anything. `note`: "keep" after a press that was too short, "nothing" where not a word was heard. */
export const ready = (note = null) => ({ ...aloud(), waits: true, note });

/** What is known after a message of Svaram's. By eye the answer brings the book's line and a sound with it. */
export function heard(question, message, now) {
  const next = hear(question, message, now);
  if (message.t !== "answer") return next;
  const { kind, book = null, sound = null } = message;
  return { ...next, kind, book, sound };
}

/** The field, with what may stand in it already. `noMic`: why the phone gave no microphone (`../mic.js`), where that has led here. */
export const field = (text = "", note = null, noMic = null) => ({ how: "typed", phase: "field", text: text.slice(0, LETTERS), note, noMic, q: null, since: 0 });

/** The open book is asked in writing only in the language she reads in (`typed_only` in `server/MESSAGES.md`): the field stands there at every press that asks, and nothing says why, for nothing is wrong. */
export const isTypedOnly = ({ here, language }) => Boolean(here?.typed_only) && here.language === language;

export const no = (words) => ({ how: "no", words });

/** It goes to the server, and stays in the field until it is taken. `q` is the page's own number for it: the same question sent
 * twice is asked once. */
export function sending(question, now) {
  const [q] = crypto.getRandomValues(new Uint32Array(1));
  return { ...question, phase: "sending", text: question.text.trim(), note: null, q, since: now };
}

export const taken = (question, now) => (question.phase === "sending" ? { ...question, phase: "thinking", question: question.text, since: now } : question);

export const written = (question, { kind, text, book, sound, tells_at: tellsAt }) => ({
  ...question, phase: "answer", question: question.text, answer: text, kind, book: book ?? null, sound: sound ?? null, tellsAt: tellsAt ?? null, note: null,
});
