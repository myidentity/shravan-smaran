// The two numbers of whoever reads alone, by the server's own rule (`server/MESSAGES.md`, "Two numbers"), and what brings the
// server to where this page is.

const MOST = 60; // more lines than this are no screen

/** What a screen before her eyes counts for, standing still or going by slowly: {line, furthest, ahead}. */
export function look({ line, furthest }, first, last) {
  const many = last - first + 1;
  if (many < 1 || many > MOST) return { line, furthest, ahead: false };
  if (first - furthest - 1 > many) return { line, furthest, ahead: true };
  return { line: first, furthest: Math.max(furthest, last), ahead: false };
}

/** The part of a view that stands in this night: {first, last}, or null. */
export function partIn(view, night) {
  const first = Math.max(view.first, night.first), last = Math.min(view.last, night.last);
  return first <= last ? { first, last } : null;
}

/** `untold`, with one more view that the server has not heard: as few as bring it to the same two numbers, or there would be one for each second in which she scrolls without a line. `from`: her
 * furthest line before this view; `night`: the last line of the night in which it is. */
export function withView(untold, { first, last }, from, night) {
  const before = untold.at(-1), view = { first, last, from, night };
  return before && isNeedless(before, view) ? withView(untold.slice(0, -1), view, before.from, night) : [...untold, view];
}

/** `view` counts also without the one before it, and nothing is lost: not how far she came with that, nor that it was the night's last line. */
function isNeedless(before, view) {
  const alone = look({ line: null, furthest: before.from }, view.first, view.last);
  return before.night === view.night && alone.line === view.first && alone.furthest >= before.last && (before.last < before.night || view.last === before.night);
}

/** The next press that has to be told so that the server is where this page is, or null when it is there, or cannot be brought.
 * `here`: {place, way, line, code, night, book} of this page; `there`: the server's `you`, and the night that is open there. */
export function nextPress(here, there) {
  const { place, way, line, code, night, book } = here;
  if (place === "asking") return null; // a question that the server does not know of any more is over: see model.js
  if (!there) return place === "door" ? null : ["begin", { code, way, ...(book ? { book } : {}) }];
  if (there.language !== code) return there.place === "door" ? ["language", { code }] : ["leave", {}];
  if (book !== there.book) {
    if (place !== "door") return ["go_on", { way: place === "text" ? "eye" : "ear", book, night }];
    return there.place === "door" ? ["open_book", { book }] : ["leave", {}]; // it is opened from the first screen alone
  }
  if (place !== "door" && night !== there.night) return ["go_on", { way: place === "text" ? "eye" : "ear", night }]; // nothing else leads into another night
  if (["reading", "paused"].includes(place) && line < there.line) return ["restart", { way }]; // `at` never goes back
  if (there.place === place && (place === "door" || there.way === way)) return null;
  return TO[place](there.place, line);
}

const TO = {
  door: () => ["leave", {}],
  reading: () => ["go_on", { way: "ear" }],
  text(from, line) {
    if (from === "asking") return ["pause", {}];
    return ["go_on", from === "reading" ? { way: "eye", line } : { way: "eye" }];
  },
  paused: (from, line) => (["reading", "asking"].includes(from) ? ["pause", { line }] : ["go_on", { way: "ear" }]),
  ended: (from) => (from === "reading" ? ["ended", {}] : ["go_on", { way: "ear" }]),
};
