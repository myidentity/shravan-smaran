// The app's own words: one file a language, and one language on the screen.

const files = new Map();
const coming = new Map();

export function loadWords(code) {
  if (!coming.has(code)) coming.set(code, fetchWords(code));
  return coming.get(code);
}

async function fetchWords(code) {
  try {
    const answer = await fetch(`/page/words/${code}.json`);
    if (!answer.ok) throw new Error(`no words for ${code}`);
    files.set(code, await answer.json());
  } catch (problem) {
    setTimeout(() => coming.delete(code), 1000); // then it may be asked for again
    throw problem;
  }
}

export const hasWords = (code) => files.has(code);

/** say("invited", {name}) in one language; say("label.back") for a name inside `label`. Of several sentences under one key each takes the values. */
export function speaker(code) {
  const words = files.get(code);
  return (key, values = {}) => {
    const found = key.split(".").reduce((part, name) => part?.[name], words);
    if (found === undefined) throw new Error(`${code} has no words for ${key}`);
    const filled = (text) => (typeof text === "string" ? text.replace(/\{(\w+)\}/g, (all, name) => values[name] ?? all) : text);
    return Array.isArray(found) ? found.map(filled) : filled(found);
  };
}
