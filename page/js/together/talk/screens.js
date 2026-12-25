// What a reader sees of the talk: the invitation over the book, the talk itself, and why it is over.

import { draw } from "../../alone/parts.js";
import { along, andThen, back, button, crown, foot, frame, lean, pair, seeking } from "../../alone/screens/frame.js";
import { html } from "../../html.js";
import { figure } from "../figures.js";
import { dots, inTheBook, inWords, isAhead, nameOf } from "../people.js";
import { asReader } from "../reader.js";
import { bench } from "./bench.js";
import { field, hanging } from "./board.js";
import { seats } from "./people.js";

const CROWD = 4; // so many others may have three dots one on the other

/** Somebody wants to talk: the inside of the wall in the place of the book's presses, for half a minute, while the book reads on above it.
 * Null when nobody asks this reader. */
export function invitation(club, say) {
  const { discussion } = club.state;
  if (!discussion || club.left(discussion.invited_ms) <= 0) return null;
  const who = club.whoIs(`p-${discussion.by}`);
  const others = inTheBook(club);
  const mine = Math.max(club.line ?? 0, club.you.line);
  const areAhead = discussion.line > mine && others.every((one) => isAhead(one, mine)); // as the dots on the bar under it say
  return html`<div class="asks-you" role="dialog" aria-labelledby="wants" data-key="invitation">${lean(figure(who.colour, "waves"), "")}
    <h1 id="wants">${say("wants_to_talk", { name: nameOf(who, say) })}</h1><p class="about" role="status">${
    say(club.trouble ? "did_not_work" : areAhead ? "ahead_of_you" : "book_waits")}</p>
    <div class="progress ${others.length >= CROWD && "crowded-bar"}" role="img" aria-label="${others.length ? inWords(club, others, say) : say("label.so_far")}">${
      along(asReader(club), club.night && dots(club, others))}</div>
    <nav class="talking">${button({ press: "not_now", word: say("not_now") })}${button({ press: "join", word: say("join"), kind: "main" })}</nav></div>`;
}

const LEFT_ALONE = ["one_left", "nobody_came"];

/** In the club's room: why the talk ended that this reader was in; that nobody is here only for as long as it is so. Whoever has begun the book finds
 * "Stop and talk" among the presses there; whoever has not may begin a new talk from here. */
export function whyOver(club, say) {
  const { over, may_discuss: may } = club.state;
  if (!over || (LEFT_ALONE.includes(over) && club.here.length > 0)) return null;
  return html`<p class="note" role="status" data-key="over">${say(`over.${over}`)}</p>
    ${may && !club.you.in_book && button({ press: "discuss", word: say("stop_and_talk") })}`;
}

export function talk(club, say) {
  const hung = hanging(club, say);
  const { kind, steps, wall } = bench(seats(club, say), club, say, hung !== null);
  return frame({
    kind: `rosy talk seats ${kind} ${hung ? `gives-${hung.level}` : ""}`,
    crown: crown({ voice: hung ? null : "open", still: !club.call.svaram.speaking, row: html`${back(say, "leave")}<p class="where">${club.state.club.name}</p>` }),
    field: field(hung, steps),
    wall: html`${wall}${tells(club, say)}${presses(club, say)}`,
  });
}

/** One sentence at most, above the presses: what is wrong now, what the phone waits for, what became of this reader's question. */
function tells(club, say) {
  const { mic, trouble, wasLong, state } = club;
  const { note, cannot } = club.discussion.now;
  if (!trouble && (club.connection.isDark || club.discussion.isCut)) return html`<p class="notice" data-key="notice">${seeking(say)}</p>`;
  const key = trouble ? "did_not_work" : mic.phoneAsks ? "press_allow" : state.enough ? "enough" : wasLong ? "was_long" : note;
  return html`<p class="notice" role="status" data-key="notice">${key && say(key)}</p>${
    cannot && !state.enough && html`<p class="knows hears-whom" role="status" data-key="cannot">${draw("svaram")}<span>${say("svaram_not_today")}</span></p>`}`;
}

function presses(club, say) {
  const { asks, now } = club.discussion;
  const isOpen = club.mic.state === "open";
  if (asks && !asks.done) return foot(button({ press: "svaram_done", sign: "done", word: say("done"), kind: "main", off: !isOpen }));
  const speak = !club.state.enough && (isOpen
    ? button({ press: "stop_talking", sign: "micoff", word: say("mute"), kind: "plain mute" })
    : button({ press: "talk", sign: "mic", word: say("talk"), kind: "plain mute", off: club.mic.state === "asking" }));
  const ask = !now.cannot && !club.state.enough && html`<button type="button" class="plain" data-press="ask_svaram" ${asks && html`aria-disabled="true"`}>${
    draw("svaram")}<span class="word-on">${say("ask_svaram")}</span></button>`;
  const on = club.call.voices.woken ? club.you.in_book && andThen(say) : button({ press: "hear_them", sign: "play", word: say("tap_to_listen"), kind: "main" });
  return foot(ask ? pair(speak, ask) : speak, on);
}
