// What starting a club needs beside the drawings of everybody: a place that is still free, and the three ways to read. Made from numbers and fixed words only.

import { svg } from "../alone/parts.js";
import { html } from "../html.js";
import { WRITE } from "../letters/drawings.js";

/** Somebody who may still come: a place kept free on the wall. */
export const free = () => html([svg("0 0 120 138", '<path class="kept-free" d="M14 138v-8c-1-26 16-36 36-40-8-7-12-20-12-37 0-22 9-34 23-34s23 12 23 34c0 17-4 30-12 37 20 4 37 14 36 40v8"/>', "person")]);

const PAIR = '<circle cx="19" cy="19" r="8" fill="var(--friend-1)"/><path d="M5 42c0-10 5-14 14-14s14 4 14 14z" fill="var(--friend-1)"/><circle cx="45" cy="19" r="8" fill="var(--you)"/><path d="M31 42c0-10 5-14 14-14s14 4 14 14z" fill="var(--you)"/>';
const WAYS = {
  together: `${PAIR}<path d="M32 39c-5-3-12-4-20-4v19c8 0 15 1 20 4 5-3 12-4 20-4V35c-8 0-15 1-20 4z" fill="var(--leaf)" stroke="var(--leaf-ink)" stroke-width="2.400" stroke-linejoin="round"/><path d="M32 39v18" stroke="var(--leaf-ink)" stroke-width="2.400"/>`,
  apart: '<path d="M26 26h26a8 8 0 0 1 8 8v10a8 8 0 0 1-8 8h-2v8l-9-8H26z" fill="var(--you)"/><path d="M12 6h28a8 8 0 0 1 8 8v14a8 8 0 0 1-8 8H24l-11 9v-9h-1a8 8 0 0 1-8-8V14a8 8 0 0 1 8-8z" fill="var(--friend-1)"/><g fill="var(--on-cover)"><circle cx="16" cy="21" r="2.800"/><circle cx="26" cy="21" r="2.800"/><circle cx="36" cy="21" r="2.800"/></g>',
  letters: WRITE,
};
/** "together": two with one book; "apart": two who talk; "letters": a letter. */
export const way = (kind) => html([svg("0 0 64 64", WAYS[kind], "way-sign")]);
