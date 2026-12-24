// A line of the book that needs more room than there is, in pieces: cut at a comma if one is near, else at a space.

/** The pieces of `text`, each of which `fits(piece)`. A single word is never cut. */
export function cut(text, fits) {
  if (fits(text)) return [text];
  const pieces = [];
  let rest = text.trim();
  while (rest && !fits(rest)) {
    const words = rest.split(/\s+/);
    let count = 1;
    while (count < words.length && fits(words.slice(0, count + 1).join(" "))) count++;
    const comma = words.slice(0, count).findLastIndex((word) => /[,;:]["'”’]?$/.test(word)) + 1;
    const taken = comma > 0 ? comma : count;
    pieces.push(words.slice(0, taken).join(" "));
    rest = words.slice(taken).join(" ");
  }
  return rest ? [...pieces, rest] : pieces;
}

/** Which piece is spoken when `share` (0 to 1) of the line's time is over: every letter takes the same time. */
export function pieceAt(pieces, share) {
  const letters = pieces.reduce((sum, piece) => sum + piece.length, 0);
  let spoken = 0;
  for (let k = 0; k < pieces.length; k++) {
    spoken += pieces[k].length;
    if (share * letters < spoken) return k;
  }
  return pieces.length - 1;
}
