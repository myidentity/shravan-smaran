// Words in rows on a canvas, which breaks no line by itself. `widthOf(words)` measures them in the letters in which they will stand.

const END = "…";

/** The words in rows of at most `wide`, and then of nearly one length, as the page's `text-wrap: balance` has them. More than `most` rows: the last one ends after a whole word
 * with "…". A single word that is wider than a row stands in one of its own, and where `most` is a number it is cut. */
export function rowsOf(words, wide, most, widthOf) {
  const rows = inRows(words, wide, widthOf);
  if (rows.length <= most && !rows.some((row) => widthOf(row) > wide)) return balanced(words, rows, wide, widthOf);
  if (most === Infinity) return rows;
  const kept = rows.slice(0, most).map((row) => (widthOf(row) > wide ? cut(row, wide, widthOf) : row));
  if (rows.length > most) kept[most - 1] = ended(rows[most - 1], wide, widthOf);
  return kept;
}

function inRows(words, wide, widthOf) {
  const rows = [];
  let row = "";
  for (const word of words.trim().split(/\s+/)) {
    const longer = row ? `${row} ${word}` : word;
    if (!row || widthOf(longer) <= wide) row = longer;
    else rows.push(row), (row = word);
  }
  return [...rows, row];
}

function balanced(words, rows, wide, widthOf) {
  for (let less = wide - 12; less > wide / 3; less -= 12) {
    const other = inRows(words, less, widthOf);
    if (other.length > rows.length || other.some((row) => widthOf(row) > less)) break;
    rows = other;
  }
  return rows;
}

/** A row after which more would come: it ends after a whole word. */
function ended(row, wide, widthOf) {
  const some = row.split(" ");
  while (some.length > 1 && widthOf(`${some.join(" ")}${END}`) > wide) some.pop();
  const kept = `${some.join(" ").replace(/[,;:.!?]$/, "")}${END}`;
  return widthOf(kept) > wide ? cut(some[0], wide, widthOf) : kept;
}

/** Of one long word, or a name, as many letters as have room. A Kannada letter is not cut in two. */
function cut(words, wide, widthOf) {
  let some = globalThis.Intl?.Segmenter ? [...new Intl.Segmenter().segment(words)].map(({ segment }) => segment) : [...words];
  while (some.length > 1 && widthOf(`${some.join("").trim()}${END}`) > wide) some = some.slice(0, -1);
  return `${some.join("").trim()}${END}`;
}

/** The letters go from `from` down to `to` until the words have room in one row; at the smallest they end with "…". The canvas keeps the size that was found. */
export function inOneRow(ctx, fontOf, words, { from, to }, wide) {
  const widthOf = (some) => ctx.measureText(some).width;
  for (let size = from; size >= to; size -= 2) {
    ctx.font = fontOf(size);
    if (widthOf(words) <= wide) return words;
  }
  return cut(words, wide, widthOf);
}
