// What Svaram tells the pages of a talk (`server/MESSAGES.md`, "Data messages in a discussion"), step by step. Every step gives a new
// object; what is not understood changes nothing.

/** What is true only while Svaram is in the call: whom it hears, who asks it, whether it thinks. */
export const QUIET = { hears: [], asked: null, thinking: false };

/** `words`: what Svaram said last, `cannot`: the day's money has come to its end, `note`: what became of this reader's own question. `across`: what one of the others said
 * aloud, put into this reader's language; it is theirs and not Svaram's, so neither of the two takes the other away. */
export const NOTHING = { ...QUIET, words: null, cannot: false, note: null, across: null };

/** What is known after a message of Svaram's. */
export function hear(told, message) {
  const step = STEPS[message.t];
  return step ? { ...told, ...step(message, told) } : told;
}

const STEPS = {
  hears: ({ people }) => (Array.isArray(people) ? { hears: people } : {}),
  asked: ({ person }) => (person ? { asked: person, note: null } : { asked: null }),
  thinking: () => ({ thinking: true, note: null }),
  says(message) {
    const words = wordsOf(message);
    return words ? { words, thinking: false, note: null } : {};
  },
  /** Without a number nothing came of what it was thinking about; with one its voice has ended, and it may think of the next already. */
  spoken: ({ q }) => (q ? {} : { thinking: false }),
  nothing: () => ({ note: "svaram_not_heard" }),
  failed: () => ({ thinking: false, note: "svaram_failed" }),
  cannot: () => ({ ...QUIET, cannot: true, note: null }),
  put_across(message, { across }) {
    const line = lineOf(message);
    return line ? { across: { ...line, nth: (across?.nth ?? 0) + 1 } } : {};
  },
};

const isText = (one) => typeof one === "string" && one.trim() !== "";

/** Who said it, in which language, how it stands in this reader's, and their own words. */
const lineOf = ({ person, language, text, said }) => ([language, text, said].every(isText) ? { person, language, text, said } : null);

/** The first sentence, the others, and under a fact that was put right the book's own; `whose` words that puts right, by their number. */
function wordsOf({ q, kind, text, sentences, quote, person }) {
  const all = Array.isArray(sentences) && sentences.length ? sentences : [text];
  if (!all.every((one) => typeof one === "string") || !all[0].trim()) return null;
  const [first, ...more] = all;
  return { q, kind, first, more: more.join(" "), quote: kind === "fact" && typeof quote === "string" ? quote : null, whose: person ?? null };
}
