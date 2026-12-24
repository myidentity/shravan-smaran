// How many rows a text of the book takes on this phone: it is measured, in the book's own letters.

let ruler = null;
const known = new Map();

function measure(text, width) {
  if (!ruler?.isConnected) {
    ruler = document.createElement("p");
    ruler.className = "book-text measure";
    ruler.ariaHidden = "true";
    document.body.append(ruler);
  }
  ruler.style.width = `${width}px`;
  ruler.textContent = "x";
  const row = ruler.getBoundingClientRect().height;
  ruler.textContent = text;
  return Math.round(ruler.getBoundingClientRect().height / row);
}

export function rows(text, width) {
  const place = `${width} ${text}`;
  if (!known.has(place)) known.set(place, measure(text, width));
  return known.get(place);
}

/** The height of one row in pixels: it grows with the phone's own text size. */
export const rowHeight = () => 1.625 * 1.44 * parseFloat(getComputedStyle(document.documentElement).fontSize);

/** What was measured is no longer true: the fonts have come, or the window has changed. */
export const forget = () => known.clear();
