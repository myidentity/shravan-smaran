// The app's own words: one file a language, and one language on the screen.

const files = new Map();

export async function loadWords(code) {
  if (files.has(code)) return files.get(code);
  const answer = await fetch(`/page/words/${code}.json`);
  if (!answer.ok) throw new Error(`no words for ${code}`);
  files.set(code, await answer.json());
  return files.get(code);
}

export const hasWords = (code) => files.has(code);

/** say("invited", {name}) in one language; say("label.back") for a name inside `label`. */
export function speaker(code) {
  const words = files.get(code);
  return (key, values = {}) => {
    const found = key.split(".").reduce((part, name) => part?.[name], words);
    if (found === undefined) throw new Error(`${code} has no words for ${key}`);
    if (typeof found !== "string") return found;
    return found.replace(/\{(\w+)\}/g, (all, name) => values[name] ?? all);
  };
}
