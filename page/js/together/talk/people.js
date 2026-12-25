// Who is in the talk, and who is still with the book: one seat for each, "You" first.

import { draw } from "../../alone/parts.js";
import { html } from "../../html.js";
import { figure } from "../figures.js";

const WITH_THE_BOOK = ["reading", "paused"];
const TILTS = [6, 3, -4, 7, -3, 4]; // no two who lean side by side hold their heads alike

export const nameOf = (person, say) => person.name.trim() || say("guest");

/** In the order in which they came, so that nobody changes seats. */
const inOrder = (people) => [...people].sort((a, b) => a.colour - b.colour || a.id - b.id);

/** Everybody the screen shows. Who is heard and who speaks is read from the call itself, whom Svaram hears from what it told. */
export function seats(club, say) {
  const { call, you, mic, discussion } = club;
  const { hears } = discussion.now;
  const open = mic.state === "open";
  const mine = { id: you.id, colour: you.colour, name: say("you"), you: true, mic: open, speaks: open && Boolean(call.speaking) };
  const others = inOrder(club.here).filter(({ id }) => id !== you.id).map((person) => {
    const { mic: heard = false, speaking = false } = call.people.get(`p-${person.id}`) ?? {};
    return { id: person.id, colour: person.colour, name: nameOf(person, say), mic: heard, speaks: speaking };
  });
  const there = new Set(others.map(({ id }) => id));
  const away = inOrder(club.state.people).filter(({ id, place }) => WITH_THE_BOOK.includes(place) && !there.has(id)).map((person) => (
    { id: person.id, colour: person.colour, name: nameOf(person, say), away: true, listens: person.place === "reading" }));
  return [mine, ...others, ...away].map((seat, i) => ({ ...seat, tilt: TILTS[i % TILTS.length], heard: seat.mic && hears.includes(seat.id) }));
}

/** What is read out for a seat. */
function label(seat, say) {
  if (seat.away) return seat.listens ? say("label.place", { name: seat.name, where: say("still_listening") }) : seat.name;
  if (seat.you) return say(seat.mic ? "label.your_mic_on" : "label.your_mic_off");
  return say(seat.speaks ? "label.speaking" : seat.mic ? "label.mic_on" : "label.mic_off", { name: seat.name });
}

const poses = (seat, looksUp) => (seat.away ? ["closed", "phones"] : [seat.speaks && "speaks", looksUp && "up"].filter(Boolean));
const microphone = (on) => html`<span class="${on ? "lit" : "off"}">${draw("sign", on ? "mic" : "micoff")}</span>`;

/** One who leans on the wall. `looksUp`: a board hangs there; `crowd`: a closed microphone is shown at "You" only; `under`: a word more. */
export const leaning = (seat, say, { looksUp = false, crowd = false, under = true } = {}) => html`<li class="${[seat.away && "away", seat.speaks && "speaking"].filter(Boolean).join(" ")}"
  style="--tilt:${seat.tilt}deg" aria-label="${label(seat, say)}" data-key="${seat.id}">${figure(seat.colour, ...poses(seat, looksUp))}<b>${
  !seat.away && (seat.mic || seat.you || !crowd) && microphone(seat.mic)}<span class="its-name">${seat.name}</span></b>${
  under && seat.listens && html`<span>${say("still_listening")}</span>`}${
  seat.heard && html`<i class="hears" role="img" aria-label="${
    seat.you ? say("you_ask_svaram") : say("label.svaram_hears", { name: seat.name })}"></i>`}</li>`;

/** Only a face, in a row of many. */
export const face = (seat, say) => html`<li class="${seat.speaks && "speaks"}" aria-label="${label(seat, say)}" data-key="${seat.id}">${
  figure(seat.colour, ...poses(seat, false))}</li>`;
