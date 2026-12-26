// The club's room: who is here, before the book, in the middle of it and after it; and the count before the book begins for all.

import { html } from "../../html.js";
import { andThen, button, crown, field, foot, frame, notice, pair } from "../../alone/screens/frame.js";
import { draw } from "../../alone/parts.js";
import { figure } from "../figures.js";
import { everybodyHere, nameOf, seat, shoulders, tilt } from "../people.js";
import { asReader } from "../reader.js";
import { whyOver } from "../talk/screens.js";
import { presses as ofThoseApart } from "./apart.js";
import { enough, meta, nameOfNight, stands, top, waits } from "./parts.js";

const BENCH = 4; // people who lean on one wall
const MOST = 12;
const STEPS = 3; // of so many the wall has room for one thing between the people and the presses

/** "All four of you are here." stands only where nobody is missing: the server knows it (`all_here`). Whoever is left in the middle of the book is not the first, and
 * nor is whoever comes while others have the book open. */
function headline(club, say, { length }) {
  const { state, here, you } = club;
  if (length === 1 && you.in_book) return say("stopped")[0];
  if (length === 1 && state.people.some(({ place }) => place === "reading" || place === "paused")) return say("others_read");
  const known = here.every((one) => state.people.some(({ id, place }) => id === one.id && place === "room"));
  return say(state.all_here && known ? "all_here" : "some_here")[Math.min(length, MOST) - 1];
}

export function here(club, say) {
  const all = everybodyHere(club, say);
  const rows = inRows(all), apart = club.state.club.kind === "apart";
  const kind = ["few", "", "many", "many steep"][all.length <= 2 ? 0 : rows.length];
  const first = html`<div class="promise-box" data-key="head"><h1>${headline(club, say, all)}</h1><p>${small(club, say, all, rows)}</p></div>`;
  return frame({
    kind: `rosy gather seats ${kind}`,
    crown: crown({ voice: "open", still: true, row: top(club, say), more: first }),
    field: field(html`${draw("view")}${rows.length > 1 ? risers(rows.slice(1)) : all.length > 2 && behind(all)}`),
    wall: html`${all.length === 1 && stands(say, "--wide:min(122px, 15dvh);right:40px")}
      ${bench(rows[0], say, { behind: rows.length === 1 && all.length > 2 })}${apart ? knows(club, say) : before(club, say, rows.length === STEPS)}
      ${notice(asReader(club), say, { dark: rows.length > 2, more: club.mic.phoneAsks ? "press_allow" : null })}${apart ? ofThoseApart(club, say) : presses(club, say, all.length)}`,
  });
}

function small({ you, state }, say, all, rows) {
  if (state.club.kind === "apart") return null;
  if (you.in_book) return all.length === 1 && say("stopped")[1];
  return rows.length < STEPS && !isLater(state) && say("nothing_to_prepare"); // for a later night somebody has: the one before it
}

const isLater = ({ night }) => (night?.number ?? 1) > 1;

/** As many on each step as on the next, and never more than have room there; the front one is the wall. */
function inRows(all) {
  const steps = Math.ceil(all.length / BENCH), rows = [];
  for (let k = 0, from = 0; k < steps; k++) {
    const many = Math.ceil((all.length - from) / (steps - k));
    rows.push(all.slice(from, (from += many)));
  }
  return rows;
}

const bench = (people, say, how = {}) => html`<ul class="bench" aria-label="${say("label.who_is_here")}" data-key="bench">${
  people.map((one, k) => seat(one, k, { ...how, behind: how.behind && isBehind(k) }))}</ul>`;

/** Of three or four every second one stands in a row behind the wall, between the shoulders of the others. */
const isBehind = (k) => k % 2 === 1;
const behind = (all) => html`<div class="second-row" aria-hidden="true" data-key="second">${all.map((one, k) =>
  html`<span class="${one.speaking && "speaking"}" style="${tilt(k)}">${isBehind(k) && figure(one.colour, "back", one.speaking && "speaks")}</span>`)}</div>`;

const risers = (rows) => html`<div class="risers" data-key="risers">${rows.reverse().map((row, step) =>
  html`<div class="riser" data-key="${step}"><ul class="bench">${row.map((one, k) => seat(one, k + step + 1))}</ul></div>`)}</div>`;

/** What Svaram does here, as it is for this reader's own language, while there can be a talk today, or that its day is used up; or why the talk is over in which they were. */
const knows = (club, say) => whyOver(club, say) || (!club.state.enough && html`<p class="knows" data-key="knows">${draw("svaram")}<span>${
  say(club.state.svaram_spent ? "svaram_not_today" : club.state.speaks_up ? "speaks_up" : "speaks_when_asked")}</span></p>`);

/** Between the people and the presses: what Svaram does, and what is read. Whoever has finished this night is told in the place of the first that it is for somebody else's sake; and
 * where only one thing has room, that and a later night's name go before everything else. */
function before(club, say, isFull) {
  const sentence = waits(club, say), over = whyOver(club, say);
  const forOthers = sentence && html`<p class="for-others" role="status" data-key="waits">${sentence}</p>`;
  const itsName = meta(club, say, { whole: !club.you.in_book });
  if (!isFull) return html`${over}${forOthers || (!over && knows(club, say))}${!(over && forOthers) && itsName}`;
  const ofTheNight = forOthers || (isLater(club.state) && itsName);
  return ofTheNight ? html`${whyOver(club, say, { briefly: true })}${ofTheNight}` : knows(club, say);
}

function presses(club, say, many) {
  const { state, you } = club;
  const talks = state.enough ? enough(say) : null;
  if (you.in_book) return html`${talks}${foot(!talks && inTheMiddle(club, say, many), andThen(say))}`;
  const start = button({ press: "start", sign: "play", word: say("start_book"), kind: "main" });
  const mic = !talks && (many > 1 || club.mic.state !== "off") && microphone(club, say);
  return html`${talks}<nav class="${mic ? "talking" : "foot"}" data-key="foot">${mic}${start}</nav>`;
}

const microphone = (club, say) => (club.mic.state === "open"
  ? button({ press: "stop_talking", sign: "micoff", word: say("mute"), kind: "plain mute" })
  : button({ press: "talk", sign: "mic", word: say("talk"), kind: "plain mute" }));

/** Whoever has begun the book can have a talk about it, with Svaram there; an open microphone can be closed. */
function inTheMiddle(club, say, many) {
  const talk = club.state.may_discuss && button({ press: "discuss", word: say("stop_and_talk") });
  const mic = (many > 1 || club.mic.state !== "off") && (club.mic.state !== "off" || !talk) && microphone(club, say);
  return mic && talk ? pair(mic, talk) : mic || talk;
}

export function count(club, say) {
  const { state, you } = club;
  const all = everybodyHere(club, say);
  const { by } = state.count;
  const night = !you.in_book && (waits(club, say) ?? (isLater(state) && nameOfNight(asReader(club), say))); // whoever stopped in the middle is taken along, into a night that is told when it begins
  const left = Math.min(5, Math.max(1, Math.ceil(club.left(state.count.left_ms) / 1000)));
  return frame({
    kind: `rosy gather seats counting ${all.length <= 2 ? "few" : ""}`,
    crown: crown({
      row: top(club, say),
      more: html`<div class="promise-box" data-key="head"><h1 role="status">${by === you.id ? say("you_start") : say("starts", { name: nameOf(club.whoIs(`p-${by}`), say) })}</h1>${
        night && html`<p role="status" data-key="night">${night}</p>`}</div>`,
    }),
    field: field(html`${draw("view", "bare")}<p class="counted" role="timer" aria-live="assertive" data-key="counted"><span data-key="${left}">${left}</span></p>`),
    wall: html`${all.length > BENCH ? shoulders(all) : bench(all, say, { how: ["phones"], quiet: true })}
      ${notice(asReader(club), say)}${foot(button({ press: "wait", sign: "stop", word: say("not_yet"), kind: "main big" }))}`,
  });
}
