// Who will read the letter that she writes, in one sentence: the others of the club as the server tells them, each with the language they read in.

import { nameOf } from "../../together/people.js";
import { hasFinished } from "../nights.js";

const NAMED = 2; // so many are named where not all have room

function names(readers, say) {
  const all = readers.map((one) => nameOf(one, say));
  const [a, b, c] = all;
  if (all.length === 1) return a;
  if (all.length === 2) return say.letters("names.two", { a, b });
  if (all.length === 3) return say.letters("names.three", { a, b, c });
  return say.letters("names.more", { a, b, n: say.letters("so_many")[all.length - NAMED] });
}

/** Whether what she writes after this night is still closed for somebody: it opens when they finish it. `people`: all the others of the club; whoever comes along later has the night
 * before them, too. */
export const readsLater = (people, about) => !people.length || people.some(({ night, far }) => !hasFinished({ night, stage: far }, about));

/** `mine`: the language of this page. */
export function whoReads(readers, mine, say) {
  if (!readers.length) return say.letters("read_by.nobody_yet");
  const languages = new Set(readers.map(({ language }) => language));
  const inOne = ({ language }) => say.letters("in_language")[language];
  if (languages.size === 1) {
    if (languages.has(mine)) return say.letters("read_by.in_yours", { names: names(readers, say) });
    return say.letters("read_by.all_in_one", { names: names(readers, say), language: inOne(readers[0]) });
  }
  if (readers.length > 2) return say.letters("read_by.each", { names: names(readers, say) });
  const [one, other] = readers;
  return say.letters("read_by.in_two", { a: nameOf(one, say), x: inOne(one), b: nameOf(other, say), y: inOne(other) });
}
