// The plates of the text: the pictures as they stand in it for whoever reads by eye, each right after its line, and when each is fetched.

import { pictures } from "../pictures.js";
import { opens } from "./screens/aside.js";

const closed = new Set(); // addresses that could not be had: their place closed, and opens again only when the picture is really there

/** What stands after this line: the line's own picture, or nothing. */
export function plateAt(night, line, say) {
  const address = night.plates[line];
  if (!address) return null;
  if (pictures.failed(address)) closed.add(address);
  if (pictures.has(address)) closed.delete(address);
  return closed.has(address) ? null : pictures.plate(address, night.printed && opens(address, say));
}

/** Those that stand on the screen, or less than a screen away, are fetched. `article`: the page of text, or null. */
export function fetchPlates(article, night) {
  if (!article || !night) return;
  const { top, bottom, height } = article.getBoundingClientRect();
  for (const [line, address] of Object.entries(night.plates)) {
    const its = article.querySelector(`[data-line="${line}"]`)?.getBoundingClientRect();
    if (its && its.bottom > top - height && its.bottom < bottom + height && !closed.has(address)) pictures.want(address);
  }
}
