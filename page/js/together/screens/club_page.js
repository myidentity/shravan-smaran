// The club's page, where somebody of the club stands before the book and after it: when they meet and what for, who belongs to it, how far each has come, and one
// thing to do. She who started the club sends the invitation from here, sets the next day, and lets somebody in again. What the server says of it:
// `server/MESSAGES.md`, `state.page`.

import { draw } from "../../alone/parts.js";
import { along, button, field, foot, frame, minutesLeft, pair, together } from "../../alone/screens/frame.js";
import { places } from "../../cards/foot.js";
import { html } from "../../html.js";
import { figure } from "../figures.js";
import { clock, meets, when } from "../hour.js";
import { dots, nameOf, tilt } from "../people.js";
import { choosing, letter, lockedOut } from "./aside.js";
import { wrongNow } from "./parts.js";

const BENCH = 4; // so many lean on the wall with words under their names; of more there are small faces, and dots on the bar
const LAST_WORDS = 2; // of an hour, "8 pm", stay on one row
const POSES = { finished: ["closed"], ahead: ["phones"], behind: ["phones"], beside: ["phones"] };
const ASIDE = { who: lockedOut, hour: choosing, letter };

export function clubPage(club, say) {
  return (club.aside && ASIDE[club.aside.what](club, say)) ?? itself(club, say);
}

/** What is known of the others. A page that a newer one has replaced is told nothing any more, so it says nothing of them. */
const known = (club) => (club.replaced ? null : club.state.page ?? club.page) ?? { people: [], mine: null };

function itself(club, say) {
  const { state, you } = club;
  const { people, mine } = known(club);
  const hour = meets(club);
  const crowd = people.length >= BENCH;
  return frame({
    kind: ["our-club", hour?.meeting && "rosy", you.inviter && "led", crowd && "crowd-of-it"].filter(Boolean).join(" "),
    crown: crown(hour, headline(club, say, hour)),
    field: field(html`${draw("view", "low", "bare")}<p class="plank" data-key="plank"><b>${state.club.name}</b></p>`),
    wall: html`${(crowd ? everybody : bench)(club, say, people, mine)}${you.inviter && next(club, say, hour)}${wrongNow(club, say)}${presses(club, say, mine)}`,
    tabs: places(club.cards, say, "club"),
  });
}

/** `state.page.people` of this one, or null: also when nobody has the name any more. */
export const ofTheClub = (club, id) => known(club).people.find((one) => one.id === id) ?? null;

// ---- when, and what for

function headline(club, say, hour) {
  const { kind, inviter } = club.state.club;
  if (hour?.meeting) return [[when(say, hour)]];
  if (hour) return [[together(when(say, hour), LAST_WORDS), say(`we.${kind}`)], kind === "apart" ? say("as_you_are") : say("nothing_before")];
  return club.you.inviter ? [[say("when_next")]] : [[say("no_day")], say("chooses", { name: nameOf(inviter, say) })];
}

/** The lamps of the tree are down while they meet. */
const crown = (hour, [[first, second], under]) => html`<header class="crown told-first" data-key="crown">${hour?.meeting && draw("voice", "wide", true)}${draw("edge")}${draw("leaves")}
  <div class="promise-box" data-key="head"><h1 class="promise">${first}${second && html`<br>${second}`}</h1>${under && html`<p>${under}</p>`}</div></header>`;

/** The day and the hour, on her page only: a press leads to choosing it. */
function next(club, say, hour) {
  const label = say(`next.${club.state.club.kind}`);
  const words = hour ? say.starting("day_and_hour", { day: day(say, hour), clock: clock(say, hour) }) : say("choose_day");
  return html`<button class="changes" type="button" data-press="when" aria-label="${label}, ${words}"><small>${label}</small><b>${words}</b>${draw("sign", "pen")}</button>`;
}

const day = (say, { days, weekday }) => (days < 2 ? say.starting(days ? "tomorrow" : "today") : say.starting("days")[weekday]);

// ---- who, and how far

/** Under this reader's own name: what is left of the part, or that it is finished or not begun. */
function left(club, say, mine) {
  if (mine === "finished" || mine === "not_begun") return say(`mine.${mine}`);
  return mine && minutesLeft({ night: club.night, line: club.you.line }, say);
}

const how = (one, say) => say(one.here ? "is_here" : `far.${one.far}`);

/** She who started the club can press on somebody whose name a browser has: that one may have lost it. */
const canBeFreed = (club, one) => club.you.inviter && one.in && one.name.trim() !== "";
const more = html`<i class="another">${draw("sign", "more")}</i>`;
const press = (one, say, kind, inside) => html`<button type="button" class="${kind}" data-press="who" data-value="${one.id}" aria-label="${say("label.more", { name: one.name })}">${inside}${more}</button>`;

const poses = (one, people) => (one.here ? (one === people.filter(({ here }) => here).at(-1) ? ["waves"] : []) : POSES[one.far] ?? []);

function bench(club, say, people, mine) {
  const me = html`<li data-key="${club.you.id}" style="${tilt(0)}">${figure(club.you.colour)}<b><span class="its-name">${say("you")}</span></b><span>${left(club, say, mine)}</span></li>`;
  return html`<ul class="bench how-far" data-key="bench">${me}${people.map((one, k) => {
    const drawn = figure(one.colour, ...poses(one, people));
    return html`<li data-key="${one.id}" style="${tilt(k + 1)}">${canBeFreed(club, one) ? press(one, say, "its-figure", drawn) : drawn}<b><span class="its-name">${nameOf(one, say)}</span></b><span>${how(one, say)}</span></li>`;
  })}</ul>`;
}

/** Five and more: how far each of them is, is seen as a dot on the bar and read out in words. */
function everybody(club, say, people, mine) {
  const window = (one, dot) => html`<i class="face">${figure(one.colour)}${dot && html`<i class="of-figure" style="--of:var(--figure-${one.colour % 12})"></i>`}</i>`;
  const words = [say("label.places"), people.map((one) => say("label.place", { name: nameOf(one, say), where: how(one, say) })).join("; ")].join(": ");
  const line = mine === "finished" ? club.night?.last : club.you.line;
  return html`<ul class="everybody" data-key="bench"><li data-key="${club.you.id}">${window(club.you)}<span class="its-name">${say("you")}</span></li>${people.map((one) =>
    html`<li data-key="${one.id}">${canBeFreed(club, one) ? press(one, say, "", window(one, true)) : window(one, true)}<span class="its-name">${nameOf(one, say)}</span></li>`)}</ul>
    <div class="progress crowded-bar" role="img" aria-label="${words}" data-key="progress">${along({ night: club.night, line }, club.night && dots(club, people))}</div>
    <p class="meta" data-key="meta"><b>${say("part")}</b><span data-key="left">${left(club, say, mine)}</span></p>`;
}

// ---- one thing to do

function presses(club, say, mine) {
  const { you, state } = club;
  const send = you.inviter && button({ press: "invite", sign: "give", word: say.starting("send") });
  if (state.club.kind !== "apart") return foot(send, button({ press: "come_in", word: say("come_in"), kind: "main" }));
  const onward = mine !== "finished" && readOn(say, "plain");
  return foot(send && onward ? pair(send, onward) : send || onward, button({ press: "come_in", sign: "club", word: say("to_the_talk"), kind: "main" }));
}

/** "And then?" of whoever reads apart: it leads to their own book. */
export const readOn = (say, kind = "main") => button({ press: "read_on", sign: "play", word: say("and_then"), kind, last: true });
