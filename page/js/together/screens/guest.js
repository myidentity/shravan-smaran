// The door of a friend, for whoever is nobody in this club yet: who invites, to what and when, and "Who are you?". The door asks nothing else, but once whether it was
// them who read alone on this phone. `../door.js` holds what they have chosen.

import { draw } from "../../alone/parts.js";
import { book, button, crown, field, foot, frame, lean, notice, together } from "../../alone/screens/frame.js";
import { html } from "../../html.js";
import { nightName } from "../../night.js";
import { free } from "../../starting/drawings.js";
import { mayBeFound } from "../doors.js";
import { figure } from "../figures.js";
import { meets, when } from "../hour.js";
import { nameOf } from "../people.js";
import { wrong } from "../reader.js";
import { doorIsShut, openDoor, writesHere } from "./open_door.js";
import { wholeMinutes } from "./parts.js";
import { row } from "./way_in.js";

const LONG = 62; // letters of a headline: more than this is set smaller
const ON_A_PRESS = 14; // letters of a club's name that have room on one
const A_ROW = 3; // names that stand beside "Somebody else"
const FEW = 7; // names that stand with "Somebody else" in two rows; with more, who invites and the book give their room

export function guest(club, say, app) {
  const { door } = club;
  if (door.other) return inAnotherClub(club, say, app);
  if (door.isShut) return doorIsShut(club, say);
  if (door.asksWhoReadHere) return wasItYou(club, say, app);
  if (mayBeFound(club)) return (club.typing ? writesHere : openDoor)(club, say, app);
  if (door.isElse || (door.writes && club.typing)) return writing(club, say);
  return door.writes ? noNames(club, say, app) : names(club, say, app);
}

const top = (club, say, app, sentence, under = null) => crown({ row: row(club, say, app), more: html`${draw("leaves")}<div class="promise-box" data-key="head"><h1 class="saying-first ${
  sentence.length > LONG && "long-name"}">${sentence}</h1>${under && html`<p>${under}</p>`}</div>` });

const invited = (club, say, app) => top(club, say, app, together(say.starting("would_like", { name: nameOf(club.state.club.inviter, say) }), 2));

/** A sentence that needs saying, where every screen says it. */
export const said = (club, say) => {
  const { sentence } = club.door;
  return sentence ? html`<p class="notice" role="status" data-key="notice">${sentence === "cannot_stand" ? say.open_club(sentence) : say.starting(sentence)}</p>` : notice({ notice: wrong(club), server: club.connection }, say);
};

export const thisIsMe = (club, say) => button({ press: "be", word: say.starting("this_is_me"), kind: "main", off: !club.door.canComeIn });

const inviter = (club) => lean(figure(club.state.club.inviter.colour, "waves"), "left:30px;--wide:min(140px, 17dvh);--tilt:-3deg");
const theBook = (say, app) => book(say, app, "--wide:min(114px, 14dvh);right:42px");

const about = (say) => html`<p class="about" data-key="about">${say("about")}</p>`;
export const meta = (club, say) => {
  const { night } = club, hour = meets(club);
  return html`<p class="meta" data-key="meta"><span data-key="minutes">${night && say.starting("read_in", { night: nightName(say), minutes: wholeMinutes(night, say) })}</span>${
    hour && html`<b data-key="hour">${when(say, hour)}</b>`}</p>`;
};

// ---- "Who are you?"

const face = (drawn) => html`<i class="face">${drawn}</i>`;
const done = html`<span class="tick">${draw("sign", "done")}</span>`;

function person({ id, name, colour, taken }, chosen, say) {
  const inside = html`${face(figure(colour))}<span class="its-name">${name}</span>`;
  if (taken) return html`<p class="taken" data-key="${id}">${inside}<small>${say.starting("is_in")}</small></p>`;
  return html`<button type="button" data-key="${id}" data-press="i_am" data-value="${id}" aria-pressed="${String(id === chosen?.id)}">${inside}${done}</button>`;
}

const somebodyElse = (say) => html`<button type="button" class="somebody" data-key="else" data-press="somebody_else" aria-pressed="false">${face(free())}<span>${say.starting("somebody_else")}</span></button>`;

function names(club, say, app) {
  const { door } = club;
  const many = door.names.length > FEW;
  const question = say.starting("who_are_you");
  return frame({
    kind: "friend-door",
    crown: invited(club, say, app),
    field: field(draw("view")),
    wall: html`${!many && html`${inviter(club)}${theBook(say, app)}${about(say)}`}${meta(club, say)}
      <h2 class="who-are-you" data-key="who-are-you">${question}</h2>
      <div class="whom ${many && "of-many-names"} ${!many && door.names.length > A_ROW && "of-two-rows"}" data-one role="group" aria-label="${question}" data-key="whom">${door.names.map((one) => person(one, door.chosen, say))}${
        !club.state.door.full && somebodyElse(say)}</div>${said(club, say)}${foot(thisIsMe(club, say))}`,
  });
}

// ---- a name of one's own, and a figure

export const itsFigure = (club, say) => html`<button type="button" class="its-figure" data-press="another_figure" aria-label="${say.starting("label.another_figure")}">${figure(club.door.figure)}<i class="another">${
  draw("sign", "turn")}</i></button>`;

export const nameField = (say, kind) => html`<input id="name" class="${kind}" type="text" maxlength="40" autocomplete="given-name" enterkeyhint="go" aria-label="${say.starting("your_first_name")}" placeholder="${
  say.starting("your_first_name")}">`;

/** With the keyboard open, or soon: one figure, one field, one press. What stands here stands in the same order as in `noNames`: else the field is another one after the
 * change from one to the other, and the keyboard closes. */
function writing(club, say) {
  const back = club.door.isElse && button({ press: "to_names", sign: "back", label: say("label.back"), kind: "round" });
  return frame({
    kind: "friend-door names-one typed",
    crown: crown({ row: html`${back || html`<span></span>`}<p class="where" data-key="where">${club.state.club.name}</p>` }),
    field: field(draw("view", "low", "bare")),
    wall: html`${lean(itsFigure(club, say), "left:30px;--wide:112px;--tilt:-3deg")}<div class="typing" data-key="typing">${nameField(say, "ask")}${thisIsMe(club, say)}</div>${said(club, say)}`,
  });
}

/** A club that the command has made: the field at once. */
function noNames(club, say, app) {
  return frame({
    kind: "friend-door names-one",
    crown: invited(club, say, app),
    field: field(draw("view")),
    wall: html`${lean(itsFigure(club, say), "left:30px;--wide:min(150px, 19dvh);--tilt:-3deg")}${theBook(say, app)}${about(say)}${meta(club, say)}
      <h2 class="who-are-you" data-key="who-are-you">${say.starting("who_are_you")}</h2><div class="typing" data-key="typing">${nameField(say, "your-name")}</div>${said(club, say)}${foot(thisIsMe(club, say))}`,
  });
}

// ---- what this phone knows already

const alone = (who, say, app) => html`${lean(who, "left:34px;--wide:min(170px, 21dvh);--tilt:4deg")}${book(say, app, "--wide:min(130px, 16dvh);right:38px")}`;

function wasItYou(club, say, app) {
  const answer = (press, [yes, more]) => html`<button type="button" data-press="${press}"><b>${yes}</b><span>${more}</span></button>`;
  return frame({
    kind: "door friend-door",
    crown: top(club, say, app, say.starting("were_you_here"), say.starting("comes_along")),
    field: field(draw("view")),
    wall: html`${alone(free(), say, app)}${said(club, say)}<nav class="even" data-key="foot">${answer("it_was_me", say.starting("yes"))}${answer("i_am_new", say.starting("no"))}</nav>`,
  });
}

function inAnotherClub(club, say, app) {
  const { name, colour } = club.door.other;
  const leads = name && name.length <= ON_A_PRESS ? say.starting("to_club", { club: name }) : say.starting("to_our_club");
  return frame({
    kind: "friend-door",
    crown: top(club, say, app, name ? say.starting("in_club", { club: name }) : say.starting("why.in_club")),
    field: field(draw("view")),
    wall: html`${alone(colour === null ? free() : figure(colour, "waves"), say, app)}${foot(button({ press: "to_the_club", sign: "club", word: leads, kind: "main" }))}`,
  });
}
