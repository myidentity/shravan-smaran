// Under an answer that says "We haven't come to that yet" (`held`): the press that leads on, and what the page itself says there. By ear and by eye, also for somebody of a club (`../together/reader.js`), who
// opens no milestone from here: a club's milestones are not theirs alone.
//
// Svaram's sentence says in which milestone the book tells it, and holds no number that could grow old. How many minutes that is from where she is now stands under it, by the sound: for whoever listens.

import { html } from "../html.js";
import { nightName } from "../night.js";
import { ofTheRest, onward } from "./onward.js";
import { button, outOfIt } from "./screens/frame.js";

const A_MINUTE = 60;
const LESS = 30; // seconds: under so many it is not yet a minute

export const isNotYet = ({ question }) => question?.kind === "held";

/** She stands at the end of the milestone that she has open, after its last line or with it before her. Who has come to that end once and is in its middle again does not. */
const isAtItsEnd = (reader) => Boolean(reader.isAfterTheLastLine || (reader.way === "eye" && reader.isAtTheEnd));
/** The row of the milestone after the one that she has open, where she may open it. */
const theNext = ({ rows, open }) => rows[rows.indexOf(open) + 1] ?? null;

/** The main press, or a plain one where the main one is held (`screens/question.js`). At an end it opens the next milestone, or is the end's own where none is here; anywhere else the book goes on from her line, or she goes back to her text. */
export function leadsOn(reader, say, kind = "main") {
  const goes = (word, value = null) => button({ press: "go_on", value, word, kind, ...(reader.way === "eye" ? { sign: "book" } : { sign: "play", last: true }) });
  if (!isAtItsEnd(reader)) return goes(reader.way === "eye" ? say.letters("read_on") : say("not_yet.reads_on"));
  const next = theNext(reader);
  if (next) return goes(say("not_yet.open", { night: nightName(say, next.number) }), next.number);
  return (reader.rests && onward(reader, say).main) ?? outOfIt(reader, say, kind); // while the server has not said whether another one is here, the way out is what it always was
}

/** What stands under Svaram's sentence, or null: at an end what is to be said of the rest of the book, else the minutes. */
export function besideIt(reader, say) {
  const words = isAtItsEnd(reader) ? ofTheRest(reader.follows, say) : minutes(reader, say);
  return words && html`<p class="beside-it" aria-live="polite" data-key="beside-it">${words}</p>`;
}

function minutes({ way, night, line, question: { tellsAt } }, say) {
  if (way === "eye" || tellsAt === null || !night || line >= Math.min(tellsAt, night.last)) return null;
  const isHere = tellsAt <= night.last;
  return inWords(say(`not_yet.${isHere ? "here" : "left"}`), (isHere ? night.start(tellsAt) : night.seconds) - night.start(line));
}

/** `words`: for less than a minute, for one, and for `{n}` of them. Rounded as the minutes in the panel are. */
function inWords([less, one, more], seconds) {
  const n = Math.max(1, Math.round(seconds / A_MINUTE));
  return seconds < LESS ? less : n === 1 ? one : more.replace("{n}", n);
}
