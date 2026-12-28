// What hangs from the tree in a talk: who asks Svaram, that it thinks, and its last words. When it puts a fact right these are a few that lead to
// the book's own sentence, which hangs under them and is the largest thing there.

import { draw } from "../../alone/parts.js";
import { html } from "../../html.js";
import { voiceBetween } from "../figures.js";
import { nameOf } from "../people.js";
import { sharesWith } from "./across.js";

const SCROLLS = 4; // the last level: what is still too long is scrolled

/** What Svaram is doing, in a few words, or null: nobody asks it, and it does not think. */
function doing(club, say) {
  const { asks, now, writing } = club.discussion;
  const me = club.you.id;
  if (asks && !asks.done) return now.hears.includes(me) ? say("you_ask_svaram") : say("one_moment")[0];
  if (now.asked && now.asked !== me) return say("asks_svaram", { name: nameOf(club.whoIs(`p-${now.asked}`), say) });
  return asks || now.thinking || writing.sent?.isTaken ? say("svaram_thinks") : null;
}

const by = (words, to) => html`<p class="by" data-key="by">${draw("svaram")}<span>${words}</span>${to}</p>`;

/** The book's own sentence, on a leaf with its cover. */
const fromTheBook = ({ quote }, say) => html`<blockquote class="book rests" aria-label="${say("label.from_the_book")}" data-key="rests">${
  draw("cover")}<div class="leaf"><p>${quote}</p></div></blockquote>`;

const says = (words) => html`<h1 data-key="first">${words.first}</h1>${words.more && html`<p class="answer" data-key="more">${words.more}</p>`}`;

/** The field between the tree and the wall: a board that hangs there, or the hill and whoever stands on `steps`. What comes to hang there is
 * read out, so its place is there from the beginning. `fits`: what has to have room, where that is no board. */
export const field = (hung, steps, fits = hung?.key) => html`<section class="field ${hung && "asked-field"}" ${fits && html`data-fits="${fits}"`} data-key="field">
  ${!hung && draw("view")}${steps}<div class="hangs" aria-live="polite" data-key="hangs">${hung?.board}</div></section>`;

/** `{board, key, level, less}`, or null when nothing hangs there. `level`: how much gives way until it hangs above the faces (../../alone/fits.js). `to(words)`: a small
 * window with whose words the book puts right. `across`: what somebody said and stands under the names meanwhile, `less`: how much that gives way (across.js). */
export function hanging(club, say, to = () => null, across = null) {
  const { now, number } = club.discussion;
  const { words } = now;
  const does = doing(club, say);
  if (!words && !does) return null;
  const { key, level, less } = sharesWith(across, `talk ${number} ${words?.q} ${does} ${club.you.language} ${innerWidth} ${innerHeight}`);
  const quiet = !club.call.svaram.speaking && !now.thinking;
  const board = html`<div class="hung ${words?.quote ? "leads" : "whole"}" ${level === SCROLLS && html`tabindex="0"`} data-key="${words ? `says ${words.q}` : "asks"}">
    <div class="cords ${now.thinking && "thinking"} ${quiet && "still"}"><i></i>${voiceBetween()}<i></i></div>
    <div class="board" data-key="board">${by(does ?? say("svaram"), words?.quote && !does && to(words))}${words && says(words)}</div>${words?.quote && fromTheBook(words, say)}</div>`;
  return { board, key, level, less };
}
