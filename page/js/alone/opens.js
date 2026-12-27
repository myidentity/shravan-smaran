// Whoever comes with the name of a book in the address (`/#book-` and its `id` on the shelf) finds that book open, on its own first screen, as if she had pressed it on the shelf. Nothing of it begins.
// Where the book is not here, or not on the shelf, the first screen stands as it always does.

import { PRESSES } from "./presses.js";

const NAMED = /^#book-([a-z_]+)$/;
const LOOK = 100, LONGEST = 10000; // milliseconds between two looks, and after which nobody waits any more

/** Takes the sign out of the address bar at once, so that a page that is loaded anew begins at the first screen. */
export function opensItsBook(reader) {
  const id = location.hash.match(NAMED)?.[1];
  if (!id) return;
  history.replaceState(null, "", location.pathname + location.search);
  const since = Date.now();
  const clock = setInterval(() => {
    if (!reader.shelf.missed) reader.shelf.fetch();
    const isKnown = reader.server.greeted && reader.shelf.told; // who she is, and which books are here
    if (isKnown || Date.now() - since > LONGEST) clearInterval(clock);
    if (isKnown && reader.place === "door" && reader.shelf.bookOf(id)?.nights) PRESSES.open_book(reader, id);
  }, LOOK);
}
