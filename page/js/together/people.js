// The people of a club on a screen: in which order, under which name, how far along, and what is read out of each.

import { html } from "../html.js";
import { draw } from "../alone/parts.js";
import { figure } from "./figures.js";

export const nameOf = (person, say) => person.name.trim() || say("guest");

/** In the order in which they came, so that nobody changes seats. */
export const inOrder = (people) => [...people].sort((a, b) => a.colour - b.colour || a.id - b.id);

/** Whoever has the book with this reader: listening, stopped, or at its end. */
export const inTheBook = (club) => inOrder(club.state.people.filter(({ place }) => place !== "room"));

const TILTS = [5, -4, 3, -6, 4, -3, 4, -4];
/** Heads are never held quite straight, and always in the same way. */
export const tilt = (k) => `--tilt:${TILTS[k % TILTS.length]}deg`;

/** Everybody in the room, this reader first: {name, colour, language, mic, speaking, label}. */
export function everybodyHere(club, say) {
  return [me(club, say), ...inOrder(club.here).map((one) => other(club, one, say))];
}

function me({ you, mic, call }, say) {
  const on = mic.state === "open";
  const label = `${say("you")}, ${tongue(you, say)}. ${say(on ? "label.your_mic_on" : "label.your_mic_off")}`;
  return { ...you, isMe: true, name: say("you"), tongue: tongue(you, say), mic: on, speaking: on && Boolean(call.speaking), label };
}

function other({ call }, person, say) {
  const { mic = false, speaking = false } = call.people.get(`p-${person.id}`) ?? {};
  const name = nameOf(person, say);
  const said = say(speaking ? "label.speaking" : mic ? "label.mic_on" : "label.mic_off", { name });
  return { ...person, name, tongue: tongue(person, say), mic, speaking, label: [said, tongue(person, say)].filter(Boolean).join(", ") };
}

/** The language somebody reads in, in the words of this reader. */
const tongue = ({ language }, say) => say("languages")[language] ?? "";

const sign = ({ mic, isMe }) => (mic ? html`<span class="lit">${draw("sign", "mic")}</span>` : isMe && html`<span class="off">${draw("sign", "micoff")}</span>`);

/** A seat on the bench: the figure, or none when it stands in the row behind; under it the name. `quiet`: nobody can speak now. */
export const seat = (one, k, { how = [], quiet = false, behind = false } = {}) => html`<li data-key="${one.id}" class="${!behind && one.speaking && "speaking"}" style="${tilt(k)}"
  aria-label="${quiet ? one.name : one.label}">${!behind && figure(one.colour, ...(one.speaking ? ["speaks"] : how))}<b>${!quiet && sign(one)}<span class="its-name">${one.name}</span></b>${
  !quiet && one.tongue && html`<span>${one.tongue}</span>`}</li>`;

/** So many that their names have no room: every face is to be seen, every second one over the shoulders of the others. */
export const shoulders = (all, how = () => ["phones"]) => html`<ul class="shoulders listening" aria-hidden="true" data-key="bench">${all.map((one, k) =>
  html`<li data-key="${one.id}" style="${tilt(k)}">${figure(one.colour, ...how(one, k))}</li>`)}</ul>`;

// ---- who has the book, on its sheet

const NAMED = 3; // so many others have room for their names beside their faces
const LISTENS = { reading: ["phones"], ended: ["closed"] };

/** This reader first, then the others: small faces on the panel, each with the colour of its dot on the bar, and up to four with their names. Without a
 * `label` it is not read out: the bar under it says of each where they are. */
export function who(club, others, say, { label = null } = {}) {
  const { you, place } = club;
  const isCrowd = others.length > NAMED;
  const all = [{ ...you, place, called: say("you") }, ...others.map((one) => ({ ...one, called: nameOf(one, say), dot: true }))];
  const face = ({ colour, place: at, dot }) => html`<i class="face">${figure(colour, ...(LISTENS[at] ?? []))}${
    dot && html`<i class="of-figure" style="--of:var(--figure-${colour % 12})"></i>`}</i>`;
  return html`<ul class="who of-${isCrowd ? "many" : all.length}" ${label ? html`aria-label="${label}"` : html`aria-hidden="true"`} data-key="who">${
    all.map((one) => html`<li data-key="${one.id}" ${label && html`aria-label="${one.called}"`}>${face(one)}${!isCrowd && html`<span class="its-name">${one.called}</span>`}</li>`)}</ul>`;
}

// ---- how far everybody is

export const CROWDED = 3; // so many others may have their dots one on the other, and the bar needs room over it

const BESIDE = 1; // so many lines before or after are no distance

/** `last`: the last line of this reader's night, where it is known. Whoever has come to the end of an earlier one stands at the first line of this, and is behind. */
export function whereIs({ place, line }, mine, last = 0) {
  if (place === "ended" && line >= last) return "finished";
  if (Math.abs(line - mine) <= BESIDE) return "beside";
  return line > mine ? "ahead" : "behind";
}

export const isAhead = (one, mine, last) => ["ahead", "finished"].includes(whereIs(one, mine, last));

/** How far everybody is, in words. */
export const inWords = (club, others, say) => [say("label.places"), others.map((one) =>
  say("label.place", { name: nameOf(one, say), where: say(whereIs(one, club.line, club.night?.last)) })).join("; ")].join(": ");

const STEP = 4.5; // per cent of the bar: a dot is so wide
const HIGH = 3; // dots, one on the other
const COLUMNS = Math.floor(100 / STEP);

/** Where the dot of each stands: over the place where they are. Of more than three at one place the others stand in the next free column. */
function placed({ night }, others) {
  const taken = new Map();
  return others.map(({ colour, id, line }) => {
    const share = (100 * night.start(Math.min(Math.max(line, night.first), night.last))) / night.seconds;
    const wanted = Math.min(COLUMNS, Math.round(share / STEP));
    const column = nearest(wanted).find((one) => (taken.get(one) ?? 0) < HIGH);
    const on = taken.get(column) ?? 0;
    taken.set(column, on + 1);
    return { id, colour, column, on };
  });
}

/** A dot for each, in the colour of their figure. */
export const dots = (club, others) => placed(club, others).map(({ id, colour, column, on }) =>
  html`<i class="place-of" data-key="${id}" style="--where:${(column * STEP).toFixed(1)}%;--of:var(--figure-${colour % 12});--on:${on}"></i>`);

/** So many dots stand one on the other where most of them do, one at least. */
export const highest = (club, others) => 1 + Math.max(0, ...placed(club, others).map(({ on }) => on));

const nearest = (wanted) => Array.from({ length: COLUMNS + 1 }, (_, k) => k).sort((a, b) => Math.abs(a - wanted) - Math.abs(b - wanted) || a - b);
