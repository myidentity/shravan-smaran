// The screens with which a club is started: how it reads, who comes along, when it meets, and the invitation. `model.js` holds what has been chosen; `presses.js` says what each
// press does.

import { draw } from "../alone/parts.js";
import { book, button, crown, field, foot, frame, lean, notice, together } from "../alone/screens/frame.js";
import { html } from "../html.js";
import { figure } from "../together/figures.js";
import { clock, when } from "../together/hour.js";
import { tilt } from "../together/people.js";
import { added, windowOf } from "./added.js";
import { anybodys, choice, ofAnOpenClub, OF_THE_GUARD, whatFor } from "./anybody.js";
import { chooser } from "./chooser.js";
import { free, way } from "./drawings.js";
import { letter } from "./letter.js";
import { MOST } from "./model.js";

const LONG = 20; // letters of the club's name: more than this is set smaller on its board
const LEAN_ON_THE_WALL = 3; // so many friends have room for their whole figure
const TWO_ROWS = 7; // so many of them stand in two rows, and leave the choice its own. Whoever has given more names sends an invitation
const STEP = { how: 1, people: 2, name: 2, our_name: 2, when: 2 };
const SCREENS = { how, people, name: aName, our_name: ourName, when: theHour, letter: ({ invitation, copied }) => letter(invitation, copied) };

/** `line`: the page's line to the server: a sentence says when it is being looked for. `typing`: the phone's keyboard is open. */
export const screen = (starting, say, app, { line, typing = false }) => SCREENS[starting.step](starting, say, app, { line, typing });

// ---- what they have in common

const step = (word, k, now) => html`<li class="${k < now && "past"}" ${k === now && html`aria-current="step"`} data-key="${k}">${k < now && draw("sign", "done")}<span>${word}</span></li>`;

function top({ step: now }, say, question) {
  const steps = html`<ol class="steps" data-key="steps">${say.starting("steps").map((word, k) => step(word, k, STEP[now]))}</ol>`;
  return crown({
    row: html`${button({ press: "step_back", sign: "back", label: say("label.back"), kind: "round" })}${steps}`,
    more: question && html`<div class="promise-box" data-key="head"><h1 class="saying-first">${question}</h1></div>`,
  });
}

/** What has to be said, where every screen says it. What the guard says stands under her words (`anybody.js`). */
function said({ notice: key }, say, line) {
  if (key in OF_THE_GUARD) return null;
  if (key && key !== "did_not_work") return html`<p class="notice" role="status" data-key="notice">${say.starting(key)}</p>`;
  return notice({ notice: key, server: line }, say);
}

const low = draw("view", "low", "bare");
const done = html`<span class="tick">${draw("sign", "done")}</span>`;

// ---- how they read

function how(starting, say, app, { line }) {
  const question = say.starting("how");
  const kind = (name) => {
    const [title, under] = say.starting("ways")[name];
    return html`<button type="button" data-press="way" data-value="${name}" aria-pressed="${String(starting.kind === name)}">${way(name)}<span><b>${title}</b>${under}</span>${done}</button>`;
  };
  return frame({
    crown: top(starting, say, together(question, 2)),
    field: field(draw("view")),
    wall: html`${lean(draw("reader", "chin", "up"), "left:30px;--wide:min(146px, 18dvh);--tilt:8deg")}${book(say, app, "--wide:min(118px, 15dvh);right:40px")}
      <div class="ways three" data-one role="group" aria-label="${question}" data-key="ways">${kind("together")}${kind("apart")}${kind("letters")}</div>${said(starting, say, line)}
      ${foot(button({ press: "next", word: say.starting("next"), kind: "main", sign: "next", last: true }))}`,
  });
}

// ---- who comes along

const another = html`<i class="another">${draw("sign", "turn")}</i>`;

/** A press on somebody's figure gives them the next free one. */
const turns = (inside, whose, name, say) => html`<button type="button" class="its-figure" data-press="another_figure" data-value="${whose}" aria-label="${
  name ? say.starting("label.another_for", { name }) : say.starting("label.another_figure")}">${inside}${another}</button>`;

const chip = ({ name }, k, say) => html`<button type="button" class="chip" data-press="take_away" data-value="${k}" aria-label="${say.starting("label.take_away", { name })}"><span class="its-name">${
  name}</span>${draw("sign", "cross")}</button>`;

const add = (say, word) => html`<button type="button" class="chip new" data-press="add_name" aria-label="${say.starting("label.add_first_name")}">${draw("sign", "plus")}<span class="word-on">${word}</span></button>`;

function onTheWall({ friends }, say) {
  if (!friends.length) return html`<ul class="bench names nobody" data-key="friends"><li>${free()}</li><li>${free()}${add(say, say.starting("add_name"))}</li><li>${free()}</li></ul>`;
  return html`<ul class="bench names" data-key="friends">${friends.map((one, k) => html`<li style="${tilt(k)}">${turns(figure(one.colour), k, one.name, say)}${chip(one, k, say)}</li>`)}<li>${free()}${
    add(say, say.starting("add"))}</li></ul>`;
}

const crew = ({ friends }, say) => html`<ul class="crew" data-key="friends">${friends.map((one, k) => html`<li>${turns(windowOf(one.colour), k, one.name, say)}${chip(one, k, say)}</li>`)}${
  friends.length < MOST && html`<li><i class="its-figure"><i class="face">${free()}</i></i>${add(say, say.starting("add"))}</li>`}</ul>`;

const nameField = (id, kind, label) => html`<input id="${id}" class="${kind}" type="text" maxlength="40" autocomplete="${id === "her-name" ? "given-name" : "off"}" enterkeyhint="done" aria-label="${label}">`;

const herRow = ({ her, wrong }, say) => html`<div class="my-name ${wrong === "her" && "is-wrong"}" data-key="her">${turns(windowOf(her.colour), "her", null, say)}<label><small>${say.starting("your_first_name")}</small>${
  nameField("her-name", "your-name", say.starting("your_first_name"))}</label></div>`;

const changes = (press, word, under = null, label = null) => html`<button class="changes" type="button" data-press="${press}" ${label && html`aria-label="${label}, ${word}"`}>${under && html`<small>${under}</small>`}<b>${
  word}</b>${draw("sign", "pen")}</button>`;

/** "Sunday, 8 pm": on a row there is no room for the whole sentence. */
function shortly({ hour }, say) {
  const day = hour.days === 0 ? say.starting("today") : hour.days === 1 ? say.starting("tomorrow") : say.starting("days")[hour.weekday];
  return say.starting("day_and_hour", { day, clock: clock(say, hour) });
}

function people(starting, say, _, { line, typing }) {
  const { anybody } = starting, own = ofAnOpenClub(starting);
  if (typing) return frame({ kind: "rosy typed", crown: top(starting, say, null), field: field(low), wall: html`${anybody && whatFor(starting, own, say)}${herRow(starting, say)}` });
  const many = !anybody && starting.friends.length > LEAN_ON_THE_WALL;
  const meets = starting.kind !== "letters"; // who write to each other have no day and no hour
  const first = meets && say.starting("first")[starting.kind], hour = meets && shortly(starting, say);
  const send = foot(anybody ? button({ press: "start_the_club", word: own("start"), kind: "main", off: starting.busy })
    : button({ press: "invite", sign: "give", word: say.starting("send"), kind: "main", off: starting.busy }));
  const plank = ["plank", starting.clubName.length > LONG && "long-name", starting.wrong === "name" && "is-wrong"].filter(Boolean).join(" ");
  const ourName = html`<button class="${plank}" type="button" data-press="our_name" data-key="plank"><small>${say.starting("our_name")}</small><b><span>${starting.clubName}</span>${draw("sign", "pen")}</b></button>`;
  return frame({
    kind: ["rosy starts", many && "crewed", anybody && "for-all"].filter(Boolean).join(" "),
    crown: top(starting, say, say.starting("who_comes")),
    field: field(html`${low}${!many && ourName}`),
    wall: html`${anybody ? html`${anybodys()}${whatFor(starting, own, say)}` : many ? crew(starting, say) : onTheWall(starting, say)}${herRow(starting, say)}${many
      ? html`<div class="pair" data-key="pair">${changes("our_name", starting.clubName, null, say.starting("our_name"))}${meets && changes("when", hour, null, first)}</div>`
      : meets && changes("when", hour, first)}${(anybody || starting.friends.length <= TWO_ROWS) && choice(starting, own)}${said(starting, say, line)}${send}`,
  });
}

// ---- a name is typed

/** "Add" keeps the keyboard for the next one. With nothing in the field, and somebody added, that is everybody: "Done" leads on. "Add" stays behind it as the same button, so that
 * it takes a press as soon as there is a name; "Done" is a new one each time, and the second tap of a double one on "Add" does not press it (guard.js). */
function aName(starting, say) {
  const { friends, typed, typedColour } = starting;
  const empty = !typed.trim(), everybody = empty && friends.length > 0;
  return frame({
    kind: "rosy typed names-one",
    crown: top(starting, say, null),
    field: field(low),
    wall: html`${lean(turns(figure(typedColour), "typed", typed.trim(), say), "left:30px;--wide:112px;--tilt:-3deg")}${added(friends, say)}<div class="typing" data-key="typing">${
      nameField("friend-name", "ask", say.starting("first_name"))}${button({ press: "add", word: say.starting("add"), kind: "main", off: empty, hidden: everybody })}${
      everybody && button({ press: "name_done", word: say("done"), kind: "main" })}</div>`,
  });
}

function ourName(starting, say) {
  return frame({
    kind: "rosy typed names-one",
    crown: top(starting, say, null),
    field: field(low),
    wall: html`<p class="its-label" data-key="label">${say.starting("our_name")}</p><div class="typing" data-key="typing">${nameField("our-name", "ask", say.starting("our_name"))}${
      button({ press: "name_done", word: say("done"), kind: "main" })}</div>`,
  });
}

// ---- when they meet

function theHour(starting, say, _, { line }) {
  return frame({
    kind: "rosy",
    crown: top(starting, say, say.starting("when")),
    field: field(html`${low}<p class="plank" aria-live="polite" data-key="plank"><small>${say.starting("first")[starting.kind]}</small><b>${when(say, starting.hour)}</b></p>`),
    wall: html`${chooser(say, starting.now, starting.meets)}${said(starting, say, line)}${foot(button({ press: "hour_done", sign: "done", word: say("done"), kind: "main" }))}`,
  });
}
