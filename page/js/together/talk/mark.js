// Which word of the book's sentence is marked: the one that Svaram has just said, with the very same letters.

const WORD = /[\p{L}\p{M}\p{N}\u200c\u200d’']+/gu;
const SHORTEST = 4; // letters: "was" and "the" stand everywhere
const isNumber = (word) => /^\p{N}+$/u.test(word);
const weight = (word) => (isNumber(word) ? Infinity : word.length);

/** The book's sentence in three parts, the marked word in the middle; null when no word stands in both. A number is what is asked about
 * more than any word, else it is the longest. */
export function parted(quote, sentence) {
  const said = new Set(sentence.match(WORD) ?? []);
  const both = [...quote.matchAll(WORD)].filter(([word]) => said.has(word) && (isNumber(word) || word.length >= SHORTEST));
  if (!both.length) return null;
  const found = both.reduce((best, one) => (weight(one[0]) > weight(best[0]) ? one : best));
  const [word] = found;
  return [quote.slice(0, found.index), word, quote.slice(found.index + word.length)];
}
