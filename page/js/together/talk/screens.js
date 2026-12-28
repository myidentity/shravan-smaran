// What a reader sees of the talk: the invitation over the book, the talk itself, and why it is over.

import { draw } from "../../alone/parts.js";
import { along, andThen, back, button, crown, foot, frame, pair, seeking } from "../../alone/screens/frame.js";
import { html } from "../../html.js";
import { figure } from "../figures.js";
import { CROWDED, dots, inTheBook, inWords, isAhead, nameOf } from "../people.js";
import { asReader } from "../reader.js";
import { AS_THEY_STOOD, CLOSER, NAMES_ALONE, putAcross, standsAlone } from "./across.js";
import { bench, inOneRow } from "./bench.js";
import { field, hanging } from "./board.js";
import { toType, typing } from "./field.js";
import { seats } from "./people.js";

/** Somebody wants to talk: the inside of the book's panel in the place of its presses, for half a minute, while the book reads on above it.
 * Null when nobody asks this reader. */
export function invitation(club, say) {
  const { discussion } = club.state;
  if (!discussion || club.left(discussion.invited_ms) <= 0) return null;
  const who = club.whoIs(`p-${discussion.by}`);
  const others = inTheBook(club);
  const mine = Math.max(club.line ?? 0, club.you.line);
  const areAhead = discussion.line > mine && others.every((one) => isAhead(one, mine, club.night?.last)); // as the dots on the bar under it say
  return html`<div class="asks-you" role="dialog" aria-labelledby="wants" data-key="invitation"><div class="caller"><i class="face">${figure(who.colour)}</i><div>
    <h1 id="wants">${say("wants_to_talk", { name: nameOf(who, say) })}</h1><p class="about" role="status">${
    say(club.trouble ? "did_not_work" : areAhead ? "ahead_of_you" : "book_waits")}</p></div></div>
    <div class="progress ${others.length >= CROWDED && "crowded-bar"}" role="img" aria-label="${others.length ? inWords(club, others, say) : say("label.so_far")}">${
      along(asReader(club), club.night && dots(club, others))}</div>
    ${foot(button({ press: "not_now", word: say("not_now") }), button({ press: "join", word: say("join"), kind: "main" }))}</div>`;
}

const LEFT_ALONE = ["one_left", "nobody_came"];

/** In the club's room: why the talk ended that this reader was in; that nobody is here only for as long as it is so. Whoever has begun the book finds
 * "Stop and talk" among the presses there; whoever has not may begin a new talk from here. `briefly`: only that press, where the sentence has no room. */
export function whyOver(club, say, { briefly = false } = {}) {
  const { over, may_discuss: may } = club.state;
  if (!over || (LEFT_ALONE.includes(over) && club.here.length > 0)) return null;
  return html`${!briefly && html`<p class="note" role="status" data-key="over">${say(`over.${over}`)}</p>`}
    ${may && !club.you.in_book && club.state.club.kind !== "apart" && button({ press: "discuss", word: say("stop_and_talk") })}`;
}

/** Whose words the book puts right: a small window at the board with their figure, read out with their name. */
function toWhom(club, whose, say) {
  const { colour, name } = whose === club.you.id ? club.you : club.whoIs(`p-${whose}`);
  const label = whose === club.you.id ? say("label.to_you") : say("label.to", { name: nameOf({ name }, say) });
  return html`<i class="face" role="img" aria-label="${label}" data-key="to">${figure(colour)}</i>`;
}

/** Who Svaram is, small under "Ask Svaram", until this reader has asked it once: nothing else on the way here says it. */
export const whoIsSvaram = ({ state, discussion, kept }, say) => !state.svaram_spent && !discussion.asks && !kept.get("asked") && html`<p class="who-svaram" data-key="who-svaram">${say("who_svaram")}</p>`;

/** `more`: a word for the whole screen, `quietly`: what stands above the presses when nothing has to be said there, `below`: the presses. A club that reads apart has its own
 * (../screens/apart.js). */
export function talk(club, say, app, { more = "", quietly = whoIsSvaram, below = presses } = {}) {
  const { isOpen } = club.discussion.writing;
  const across = isOpen || isTold(club) ? null : club.discussion.now.across; // the field to type in needs the room, and what is wrong now has this place
  const hung = isOpen ? toType(club, say) : hanging(club, say, ({ whose }) => whose && toWhom(club, whose, say), across);
  const alone = hung ? null : standsAlone(across, club), stand = alone?.stand ?? AS_THEY_STOOD;
  const all = seats(club, say);
  const { kind, steps, wall } = bench(all, club, say, { looksUp: hung !== null, isClose: stand !== AS_THEY_STOOD, pointsAt: across?.person ?? null });
  return frame({
    kind: `rosy talk seats ${isOpen ? "types" : more} ${kind} ${hung ? `gives-${hung.level}` : STANDS[stand]}`,
    crown: crown({ voice: hung ? null : "open", still: !club.call.svaram.speaking, row: html`${wayOut(club, say)}<p class="where">${club.state.club.name}</p>` }),
    field: field(hung, steps, (hung ?? alone)?.key),
    wall: html`${wall}${tells(club, say, isOpen ? () => null : quietly, across !== null)}${putAcross(club, say, across && { less: (hung ?? alone).less, named: !inOneRow(all) })}${isOpen ? typing(club, say) : below(club, say)}`,
  });
}

const STANDS = { [AS_THEY_STOOD]: "", [CLOSER]: "closer", [NAMES_ALONE]: "names-alone" }; // css/talk.css

/** Out of the talk, or from the field back to it. */
export const wayOut = ({ discussion: { writing } }, say) => back(say, writing.isOpen ? "back_to_talk" : "leave");

const isSought = ({ trouble, connection, discussion }) => !trouble && (connection.isDark || discussion.isCut);
const whatIsWrong = ({ mic, trouble, state }) => (trouble ? "did_not_work" : mic.phoneAsks ? "press_allow" : state.enough ? "enough" : null);
/** That her microphone has closed by itself, and what became of her question. */
const whatIsSaidOnce = ({ wasLong, discussion }) => (wasLong ? "was_long" : discussion.now.note);

/** Whether `tells` has a sentence that nothing may stand in the place of: what is wrong for as long as it is so, what is said once until it has been read. */
function isTold(club) {
  const { now, isRead } = club.discussion;
  return Boolean(isSought(club) || whatIsWrong(club) || now.cannot || (whatIsSaidOnce(club) && !isRead));
}

/** One sentence at most, above the presses: what is wrong now, what the phone waits for, what became of this reader's question. `isTaken`: what somebody said stands in its place. */
function tells(club, say, quietly, isTaken) {
  const { state } = club;
  const { cannot } = club.discussion.now;
  if (isSought(club)) return html`<p class="notice" data-key="notice">${seeking(say)}</p>`;
  if (isTaken) return html`<p class="notice" role="status" data-key="notice"></p>`;
  const key = whatIsWrong(club) ?? whatIsSaidOnce(club);
  return html`<p class="notice" role="status" data-key="notice">${key && say(key)}</p>${!key && !cannot && quietly(club, say)}${
    cannot && !state.enough && html`<p class="knows hears-whom" role="status" data-key="cannot">${draw("svaram")}<span>${say("svaram_not_today")}</span></p>`}`;
}

/** While this reader asks Svaram, only the end of it can be pressed, or that they would rather type; null when they do not ask. */
export function doneAsking(club, say) {
  const { asks } = club.discussion;
  if (!asks || asks.done) return null;
  const done = button({ press: "svaram_done", sign: "done", word: say("done"), kind: "main", off: club.mic.state !== "open" });
  return pair(button({ press: "type_svaram", sign: "pen", word: say("type_instead"), kind: "quiet" }), done);
}

export const microphone = ({ mic, state }, say, kind = "plain mute") => !state.enough && (mic.state === "open"
  ? button({ press: "stop_talking", sign: "micoff", word: say("mute"), kind })
  : button({ press: "talk", sign: "mic", word: say("talk"), kind, off: mic.state === "asking" }));

export const askSvaram = ({ discussion: { asks, now, writing }, state }, say, kind = "plain") => !now.cannot && !state.enough && html`<button type="button" class="${kind}" data-press="ask_svaram" ${
  (asks || writing.sent) && html`aria-disabled="true"`}>${draw("svaram")}<span class="word-on">${say("ask_svaram")}</span></button>`;

export const hearThem = (say) => button({ press: "hear_them", sign: "play", word: say("tap_to_listen"), kind: "main" });

/** `onward`: the press that leads out of the talk; null where there is none. */
export function presses(club, say, onward = club.you.in_book && andThen(say)) {
  const done = doneAsking(club, say);
  if (done) return foot(done);
  const speak = microphone(club, say), ask = askSvaram(club, say);
  const on = club.call.voices.woken ? onward : hearThem(say);
  return foot(ask ? pair(speak, ask) : speak, on);
}
