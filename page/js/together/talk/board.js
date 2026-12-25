// What hangs from the tree in a talk: who asks Svaram, that it thinks, and its last words, with the book's own sentence under a fact.

import { draw } from "../../alone/parts.js";
import { levelOf } from "../../alone/fits.js";
import { html } from "../../html.js";
import { voiceBetween } from "../figures.js";
import { nameOf } from "./people.js";
import { parted } from "./mark.js";

const SCROLLS = 4; // the last level: what is still too long is scrolled

/** What Svaram is doing, in a few words, or null: nobody asks it, and it does not think. */
function doing(club, say) {
  const { asks, now } = club.discussion;
  const me = club.you.id;
  if (asks && !asks.done) return now.hears.includes(me) ? say("you_ask_svaram") : say("one_moment")[0];
  if (now.asked && now.asked !== me) return say("asks_svaram", { name: nameOf(club.whoIs(`p-${now.asked}`), say) });
  return asks || now.thinking ? say("svaram_thinks") : null;
}

const by = (words) => html`<p class="by" role="status" data-key="by">${draw("svaram")}<span>${words}</span></p>`;

/** The book's own sentence, on a leaf with its cover. */
function fromTheBook({ quote, first }, say) {
  const parts = parted(quote, first);
  return html`<blockquote class="book rests" aria-label="${say("label.from_the_book")}" data-key="rests">${draw("cover")}<div class="leaf"><p>${
    parts ? html`${parts[0]}<mark>${parts[1]}</mark>${parts[2]}` : quote}</p></div></blockquote>`;
}

const says = (words) => html`<h1 data-key="first">${words.first}</h1>${words.more && html`<p class="answer" data-key="more">${words.more}</p>`}`;

/** `{field, level}`, or null when nothing hangs there. `level`: how much gives way until it hangs above the faces (../../alone/fits.js). */
export function board(club, say) {
  const { now, number } = club.discussion;
  const { words } = now;
  const does = doing(club, say);
  if (!words && !does) return null;
  const key = `talk ${number} ${words?.q} ${does} ${club.you.language} ${innerWidth} ${innerHeight}`;
  const level = levelOf(key);
  const quiet = !club.call.svaram.speaking && !now.thinking;
  const field = html`<section class="field asked-field" data-fits="${key}" data-key="field"><div class="hangs" aria-live="polite" ${
    level === SCROLLS && html`tabindex="0"`} data-key="hangs">
    <div class="hung ${!words?.quote && "whole"}" data-key="${words ? `says ${words.q}` : "asks"}">
      <div class="cords ${now.thinking && "thinking"} ${quiet && "still"}"><i></i>${voiceBetween()}<i></i></div>
      <div class="board" data-key="board">${by(does ?? say("svaram"))}${words && says(words)}</div>
      ${words?.quote && fromTheBook(words, say)}</div></div><div class="over-the-faces"></div></section>`;
  return { field, level };
}
