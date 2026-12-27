// What somebody wrote who started a club, its name and what it is for, stands as it was written, whatever language the page is in. The mark of its language, by its letters, says to the sheet of styles
// in which face it is set, and to whoever has the screen read out how it is said.

import { html } from "../html.js";

const LETTERS = { kn: "Kannada", "und-Deva": "Devanagari", ta: "Tamil", te: "Telugu", bn: "Bengali", gu: "Gujarati" };
const SCRIPTS = Object.entries(LETTERS).map(([language, script]) => [language, new RegExp(`\\p{Script=${script}}`, "u")]);
const OTHERWISE = "en";

/** Of a word: the language of its letters, or null where it has none. */
const languageOf = (word) => SCRIPTS.find(([, letters]) => letters.test(word))?.[0] ?? (/\p{L}/u.test(word) ? OTHERWISE : null);

/** [{language, text}]: runs of words in the same letters. What has no letters goes with what stands before it. */
export function runs(text) {
  const parts = [];
  for (const word of text.split(" ")) {
    const last = parts.at(-1), language = languageOf(word);
    if (last && (language === null || last.language === null || language === last.language)) Object.assign(last, { language: last.language ?? language, text: `${last.text} ${word}` });
    else parts.push({ language, text: word });
  }
  return parts.map(({ language, text: some }) => ({ language: language ?? OTHERWISE, text: some }));
}

/** {language, words}: the mark for the whole, and its markup, for an element of the class `own`: whatever else is in another language than the page is not shown (`bench.css`). Where it is in two languages the whole is set as the one whose letters need more room, and each part has its own mark. */
export function asWritten(text) {
  const parts = runs(text), roomy = parts.find(({ language }) => language !== OTHERWISE) ?? parts[0];
  return { language: roomy.language, words: parts.length === 1 ? text : parts.map((part, k) => html`<span class="own" lang="${part.language}">${k ? ` ${part.text}` : part.text}</span>`) };
}
