// The club's page, where somebody of the club stands before the book and after it: when they meet and what for, who belongs to it, how far each has come, and one
// thing to do. She who started the club sends the invitation from here, sets the next day, and lets somebody in again. What the server says of it:
// `server/MESSAGES.md`, `state.page`.

import { draw } from "../../alone/parts.js";
import { along, button, field, foot, frame, minutesLeft, pair, together } from "../../alone/screens/frame.js";
import { places } from "../../cards/foot.js";
import { html } from "../../html.js";
import { nobodyNew, sure } from "../../leaving/take_out.js";
import { writingClub } from "../../letters/read/club_page.js";
import { nightName } from "../../night.js";
import { mayInvite, somebodyCame } from "../doors.js";
import { figure } from "../figures.js";
import { clock, meets, when } from "../hour.js";
import { dots, highest, nameOf, tilt } from "../people.js";
import { choosing, letter, lockedOut } from "./aside.js";
import { itsDoor } from "./its_door.js";
import { wrongNow } from "./parts.js";

const BENCH = 4; // so many lean on the wall with words under their names; of more there are small faces, and dots on the bar
const LONG = 24; // letters of a club's name that have one row beside the way out
const LAST_WORDS = 2; // of an hour, "8 pm", stay on one row
const POSES = { finished: ["closed"], ahead: ["phones"], behind: ["phones"], beside: ["phones"] };
const ASIDE = { who: lockedOut, hour: choosing, letter, door: itsDoor, take_out: sure, nobody_new: nobodyNew };

export function clubPage(club, say) {
  const itself = club.state.club.kind === "letters" ? writingClub : ofWhoMeets;
  return (club.aside && ASIDE[club.aside.what]?.(club, say)) ?? itself(club, say);
}

/** What is known of the others. A page that a newer one has replaced is told nothing any more, so it says nothing of them. */
export const known = (club) => (club.replaced ? null : club.state.page ?? club.page) ?? { people: [], mine: null };

/** Where she herself stands: in which night, how far in it, and which one she may begin. Of herself such a page still says what it was told last. */
export const standing = (club) => ({ night: 1, mine: null, begins: null, ...club.page });

/** The lines of the night in which she stands: the bar, its dots and the minutes are of that one. Another one is not fetched. */
export const nightHere = (club) => club.nights.get(club.language, standing(club).night);

function ofWhoMeets(club, say) {
  const { you } = club;
  const { people, mine } = known(club);
  const hour = meets(club);
  const crowd = people.length >= BENCH;
  return frame({
    kind: ["our-club", hour?.meeting && "rosy", you.inviter && "led", crowd && "crowd-of-it"].filter(Boolean).join(" "),
    crown: crown(club, say, hour),
    field: field(draw("view", "low", "bare")),
    wall: html`${(crowd ? everybody : bench)(club, say, people, mine)}${you.inviter && next(club, say, hour)}${wrongNow(club, say)}${presses(club, say)}`,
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
  if (club.you.inviter) return [[say("when_next")]];
  return [[say("no_day")], inviter && say("chooses", { name: nameOf(inviter, say) })]; // in a club of the app's own nobody chooses one
}

/** The club's name, and small beside it, far from the thumb, the way out of the club. A page that a newer one has replaced cannot leave. */
export const nameAndWayOut = (club, say) => html`<div class="row">${itsName(club, say)}${
  !club.replaced && html`<button type="button" class="leaves-club" data-press="leave_club">${say.leaving("leave")}</button>`}</div>`;

/** Whoever started one that anybody may find has under its name how that is now, and behind it what they can make of that. */
function itsName({ state, replaced }, say) {
  const { name, door } = state.club, long = name.length > LONG && "long-name";
  if (replaced || !state.page?.doors) return html`<p class="place ${long}" data-key="place">${name}</p>`;
  return html`<button type="button" class="place its-door ${long}" data-press="its_door" data-key="place"><b>${name}</b><small>${say.open_club(`door.${door}`)}${draw("sign", "next")}</small></button>`;
}

/** The lamps of the tree are down while they meet. */
function crown(club, say, hour) {
  const [[first, second], under] = headline(club, say, hour);
  return html`<header class="crown told-first" data-key="crown">${hour?.meeting && draw("voice", "wide", true)}${draw("edge")}${draw("leaves")}${nameAndWayOut(club, say)}
  <div class="promise-box" data-key="head"><h1 class="promise">${first}${second && html`<br>&#32;${second}`}</h1>${under && html`<p>${under}</p>`}</div></header>`;
}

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
  return mine && minutesLeft({ night: nightHere(club), line: club.you.line }, say);
}

/** Who is in another night than this reader has it said in which: "finished" alone would be taken for hers. */
function how(club, one, say) {
  if (one.here) return say("is_here");
  const { night = 1, far } = one;
  if (night === standing(club).night || far === "not_begun") return say(`far.${far}`);
  return say(far === "finished" ? "of_night.finished" : "of_night.inside", { night: nightName(say, night) });
}

/** She who started the club can press on whoever has come in: that one may have lost the name, or is to be taken out. A name that waits is nobody yet. */
const canBePressed = (club, one) => club.you.inviter && one.in;
const more = html`<i class="another">${draw("sign", "more")}</i>`;
const press = (one, say, kind, inside) => html`<button type="button" class="${kind}" data-press="who" data-value="${one.id}" aria-label="${say("label.more", { name: nameOf(one, say) })}">${inside}${more}</button>`;

const poses = (one, people) => (one.here ? (one === people.filter(({ here }) => here).at(-1) ? ["waves"] : []) : POSES[one.far] ?? []);

function bench(club, say, people, mine) {
  const me = html`<li data-key="${club.you.id}" style="${tilt(0)}">${figure(club.you.colour)}<b><span class="its-name">${say("you")}</span></b><span>${left(club, say, mine)}</span></li>`;
  return html`<ul class="bench how-far" data-key="bench">${me}${people.map((one, k) => {
    const drawn = figure(one.colour, ...poses(one, people));
    return html`<li data-key="${one.id}" style="${tilt(k + 1)}">${canBePressed(club, one) ? press(one, say, "its-figure", drawn) : drawn}<b><span class="its-name">${nameOf(one, say)}</span></b><span>${how(club, one, say)}</span></li>`;
  })}</ul>`;
}

/** Five and more, and in a club that writes always: how far each of them is, is seen as a dot on the bar and read out in words. `below`: what stands under the bar in the
 * place of the part's name and what is left of it. */
export function everybody(club, say, people, mine, { kind = "", below = null } = {}) {
  const window = (one, dot) => html`<i class="face">${figure(one.colour)}${dot && html`<i class="of-figure" style="--of:var(--figure-${one.colour % 12})"></i>`}</i>`;
  const words = [say("label.places"), people.map((one) => say("label.place", { name: nameOf(one, say), where: how(club, one, say) })).join("; ")].join(": ");
  const night = nightHere(club), line = mine === "finished" ? night?.last : club.you.line;
  return html`<ul class="everybody ${kind}" data-key="bench"><li data-key="${club.you.id}">${window(club.you)}<span class="its-name">${say("you")}</span></li>${people.map((one) =>
    html`<li data-key="${one.id}">${canBePressed(club, one) ? press(one, say, "", window(one, true)) : window(one, true)}<span class="its-name">${nameOf(one, say)}</span></li>`)}</ul>
    <div class="progress crowded-bar" style="--high:${night ? highest({ night }, people) : 1}" role="img" aria-label="${words}" data-key="progress">${along({ night, line }, night && dots({ night }, people))}</div>
    ${below ?? html`<p class="meta" data-key="meta"><b>${partHere(club, say)}</b><span data-key="left">${left(club, say, mine)}</span></p>`}`;
}

/** What the part is called. That of a later night is told at her own book alone (`reader.nights`), so here its night stands for it. */
const partHere = (club, say) => (standing(club).night === 1 ? say("part") : nightName(say, standing(club).night));

// ---- one thing to do

function presses(club, say) {
  const { state } = club, { send, quiet } = invitation(club, say);
  if (state.club.kind !== "apart") return html`${foot(send, button({ press: "come_in", word: say("come_in"), kind: "main" }))}${quiet}`;
  const onward = toHerBook(standing(club), say, "plain");
  const talk = button({ press: "come_in", sign: "club", word: say("to_the_talk"), kind: "main" });
  if (quiet && onward) return html`${foot(besideHerBook(standing(club), onward, talk))}${quiet}`; // one row, or a low phone has no room for the figures
  return html`${foot(send && onward ? besideHerBook(standing(club), send, onward) : send || onward, talk)}${quiet}`;
}

/** To send it is what she who started the club does first: `send`, a press in the row. Once somebody has come, the row is for what is hers to do now, and it stays as a line under it: `quiet`. */
export function invitation(club, say) {
  if (!mayInvite(club)) return {};
  const word = say.starting("send");
  if (!somebodyCame(known(club))) return { send: button({ press: "invite", sign: "give", word }) };
  return { quiet: html`<button type="button" class="with-others" data-press="invite" data-key="invite"><u>${word}</u></button>` };
}

/** To their own book from a club that reads apart, here and in its room. Who has not begun a night is told which one: to read the first, to begin the next. Nothing once there is none.
 * `page`: `standing` of this club, or null. */
export function toHerBook(page, say, kind) {
  const { mine, begins } = page ?? {};
  if (mine === "not_begun") return readOn(say, kind, say.letters("step.read", { night: nightName(say) }));
  if (mine !== "finished") return readOn(say, kind);
  return begins ? readOn(say, kind, beginNight(begins, say)) : null;
}
export const beginNight = (number, say) => say("begin_night", { night: nightName(say, number) });

/** Two presses in one row. "Read to Milestone One" is longer than "And then?": then the two stand there without their signs. */
export const ofWords = (one, other) => html`<div class="pair of-words" data-key="pair">${one}${other}</div>`;
export const besideHerBook = (page, other, onward) => (["not_begun", "finished"].includes(page?.mine) ? ofWords : pair)(other, onward);

/** "Read on" is for who stands in the middle of it. Whether it is read to them there or they read it, this page is not told: so nothing says that it plays. */
export const readOn = (say, kind = "main", word = say.letters("read_on")) => button({ press: "read_on", sign: "book", word, kind });
