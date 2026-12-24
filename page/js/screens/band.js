// The line being read, and how much of it there is room for.

import { rowHeight, rows } from "../fit.js";
import { cut, pieceAt } from "../pieces.js";

const BESIDE = 56; // what stands left and right of the book's words, in pixels
const EDGES = 4;
const THREE_LINES = 306; // the line before, the line itself, the line after
const NORMAL = 138;
const SHORT = 700; // a window lower than this has less room for a question
const REST = 353; // everything on the reading screen that is not the book's lines

const column = () => Math.min(480, document.documentElement.clientWidth);
const space = () => document.querySelector(".lines")?.clientHeight ?? window.innerHeight - REST;
const rowsIn = (height) => Math.max(1, Math.floor((height - EDGES) / rowHeight()));

/** The part of her line to be shown: {text, k, long}. `long`: it takes the room of the lines before and after too. */
export function band(club) {
  const { night, line, asking } = club;
  const text = night.text(line);
  const width = column() - BESIDE;
  const asks = asking || club.place === "asking";
  const whole = rows(text, width);
  if (!asks && whole <= rowsIn(NORMAL)) return { text, k: 0, long: false };
  const most = asks ? (window.innerHeight < SHORT ? 2 : 3) : rowsIn(Math.min(THREE_LINES, space()));
  const pieces = cut(text, (piece) => rows(piece, width) <= most);
  const share = (club.book.second - night.start(line)) / Math.max(0.1, night.end(line) - night.start(line));
  const k = pieceAt(pieces, Math.max(0, Math.min(0.999, share)));
  return { text: pieces[k], k, long: !asks };
}
