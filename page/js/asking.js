// One question to Svaram, from the press to the answer: what the page knows of it. Every step gives a new object.

export const WORDS_AFTER = 3000; // thinking for so long: "No answer yet"
export const AGAIN_AFTER = 10000; // and for so long: she may ask the same once more

export function newQuestion() {
  return { ask: null, phase: "listening", heard: "", note: null, q: null, question: "", answer: "", kind: null, tellsAt: null, since: 0, speaking: false };
}

/** What is known after a message of Svaram's. */
export function hear(asking, message, now) {
  const step = STEPS[message.t];
  return step ? { ...asking, ...step(asking, message, now) } : asking;
}

const STEPS = {
  heard({ phase }, { text }) {
    if (typeof text !== "string" || phase === "thinking") return {};
    if (!text.trim()) return phase === "listening" ? { heard: "" } : {};
    return { phase: "listening", heard: text, note: null, speaking: false };
  },
  thinking: (_, { q, text }, now) => ({ phase: "thinking", q, question: text, note: null, since: now, speaking: false }),
  /** `tellsAt`: the later line that tells what was asked too early. Said once more, the same answer comes without it, and keeps it. */
  answer: (asking, { q, text, kind = null, tells_at: tellsAt = asking.q === q && asking.phase === "answer" ? asking.tellsAt : null }, now) => ({
    phase: "answer", q, answer: text, kind, tellsAt: tellsAt ?? null, note: null, since: now, speaking: true,
  }),
  spoken: () => ({ speaking: false }),
  nothing: () => ({ phase: "listening", heard: "", note: "nothing" }),
  failed: ({ q }, message) => ({ note: "failed", q: message.q ?? q, speaking: false }),
};

/** "Done": the dots come at once; what Svaram heard follows. */
export function done(asking, now) {
  return { ...asking, phase: "thinking", q: null, question: asking.heard, note: null, since: now };
}

/** The same question once more, or the same answer. */
export function onceMore(asking, now) {
  return { ...asking, note: null, since: now, speaking: asking.phase === "answer" };
}

export const mayAskAgain = (asking, now) =>
  asking.phase === "thinking" && (asking.note === "failed" || now - asking.since >= AGAIN_AFTER);

export const stillNoAnswer = (asking, now) => asking.phase === "thinking" && now - asking.since >= WORDS_AFTER;
