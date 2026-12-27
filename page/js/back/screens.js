// The first screen of whoever has finished a night: how far she has come, the nights of the book, when the book suits her, and what she kept from it.

import { ofTheRest, seeTheCards } from "../alone/onward.js";
import { draw } from "../alone/parts.js";
import { button, crown, field, foot, frame, notice, pair, partName, readOn, shareKept, toTheShelf } from "../alone/screens/frame.js";
import { toHerClub, top } from "../alone/screens/first.js";
import { places } from "../cards/foot.js";
import { html } from "../html.js";
import { moonName, nightName } from "../night.js";
import { moonOf, moonToCome, timeSign } from "./drawings.js";
import { HOURS } from "./hour.js";

/** From the day after she chose on, one sentence greets her with her hour: where nothing of the book waits, only on a day on which cards do. */
function head({ hour, cards, finishedLast, rests }, say) {
  const greets = hour.isLater && (!rests || cards.any.today) && html`<p data-key="greets">${say.back(`greets.${hour.which}`)} ${say.back(cards.any.today ? "cards_here" : "book_here")}</p>`;
  return html`<div class="promise-box" data-key="head"><h1>${say.back("finished", { night: nightName(say, finishedLast.number) })}</h1>${greets}</div>`;
}

const sign = (name) => draw("sign", name);
const minutes = (n, say, one, many) => (n === 1 ? say(one) : say(many, { n }));

/** How it goes on for her: it is read to her, or she reads on. */
const on = ({ way }, say) => (way === "eye" ? { sign: "book", word: say.letters("read_on") } : { sign: "play", word: say("and_then") });

/** What the moon of a night does: "And then?" or "Read on" goes on where she stopped, and has the light of the place one is in; "Once more" begins anew; "Begin" stands on the main press, and
 * the moon does the same. `value`: the night's number, where it is not the one she has open. Minutes stand only where something of the night is still to be heard for the first time. */
function pressOf(row, reader, say) {
  const stage = reader.stageOf(row), isOpen = row === reader.open;
  const said = (word) => html`<span class="word-on">${word}</span>`;
  const { word: onward, sign: its } = on(reader, say);
  const goesOn = html`<span class="does goes-on">${its === "book" && sign(its)}${said(onward)}${its === "play" && sign(its)}</span>`;
  const how = { value: isOpen ? null : row.number, stage };
  if (stage === "not_begun") return { ...how, press: "go_on", word: say.back("begin"), does: null, time: minutes(row.minutes, say, "minute", "minutes") };
  if (stage === "inside") return { ...how, press: "go_on", word: onward, does: goesOn, time: minutes(row.left ?? row.minutes, say, "minute_left", "minutes_left") };
  if (isOpen && reader.isInside) return { ...how, press: "go_on", word: onward, does: goesOn };
  return { ...how, press: "restart", word: say.back("once_more"), does: html`<span class="does">${sign("again")}${said(say.back("once_more"))}</span>` };
}

/** A night that is here is ONE press: its moon, and on the foot of the moon what the press does. */
function aNight(row, reader, say) {
  const { press, value, stage, word, does, time } = pressOf(row, reader, say);
  const name = nightName(say, row.number), part = partName({ open: row, language: reader.language }, say);
  const label = say.back("label.again", { night: name, part, press: word });
  const isNewest = row === reader.rows.at(-1);
  return html`<li data-key="${row.number}" class="${isNewest && "newest"}"><button type="button" class="its-moon" data-press="${press}" ${value && html`data-value="${value}"`} aria-label="${label}">${moonOf(row.number, stage, say.of)}${
    stage === "finished" && html`<i class="was-read">${sign("done")}</i>`}${does}</button><b>${moonName(say, row.number)}</b><span class="part">${part}</span>${time && html`<span class="time">${time}</span>`}</li>`;
}

/** The one after them is no press, and a book that is over has none. That it is not here is said in one sentence under all of them where nothing else waits (`ofTheRest`). While the server has not heard yet that the last one is finished, nobody knows whether there is another. */
function toCome({ rows, rests }, say) {
  if (rests === "over") return null;
  const { number, stage } = rows.at(-1);
  const isKnown = rows.length > 1 || stage === "finished";
  return html`<li data-key="${number + 1}" class="to-come"><i class="its-moon">${moonToCome()}</i><b aria-label="${nightName(say, number + 1)}">${moonName(say, number + 1)}</b><span class="${rows.length === 1 && "part"}">${isKnown && !rests && say.back("not_here_yet")}</span></li>`;
}

const nights = (reader, say) =>
  html`<ul class="nights ${reader.rows.length > 1 && "many"}" aria-label="${say.back("label.nights")}" data-key="nights">${reader.rows.map((row) => aNight(row, reader, say))}${toCome(reader, say)}</ul>`;

/** Nothing of the book waits: she is led to her cards where one does today, to what she kept, and to the whole shelf. */
function elsewhere(reader, say) {
  const today = reader.cards.any.today, share = shareKept(reader, say, today ? "plain" : "main");
  if (!share) return toTheShelf(say);
  return today ? [pair(share, toTheShelf(say, "plain")), seeTheCards(say, "main")] : [toTheShelf(say, "plain"), share];
}

/** The main press belongs to a night that she has not heard to its end: "Begin", or "And then?" or "Read on" where she is half-way in it while she hears an earlier one again. Else it is what she kept. */
function presses(reader, say) {
  if (reader.rests) return elsewhere(reader, say);
  const next = reader.rows.find((row) => reader.stageOf(row) !== "finished");
  if (!next) return shareKept(reader, say, "main");
  const isWaiting = reader.stageOf(next) === "not_begun", { sign: its, word: goesOn } = on(reader, say), word = isWaiting ? say.back("begin") : goesOn;
  const label = isWaiting ? null : `${nightName(say, next.number)}. ${word}`; // two moons say the same there
  const how = { value: next === reader.open ? null : next.number, word, label };
  const onward = its === "book" ? readOn(say, how) : button({ ...how, press: "go_on", sign: its, kind: "main", last: true });
  const share = shareKept(reader, say);
  return share ? pair(share, onward) : onward;
}

/** One at most; the same press takes it off. */
function times({ hour }, say) {
  const one = (which) => html`<button type="button" data-press="suits" data-value="${which}" data-key="${which}" aria-pressed="${String(hour.which === which)}">${
    hour.which === which ? html`<i class="chosen">${sign("done")}</i>` : timeSign(which)}<span class="word-on">${say.back("hours")[which]}</span></button>`;
  return html`<div class="times" data-one role="group" aria-label="${say.back("when")}" data-key="hours">${HOURS.map(one)}</div>`;
}

export function home(reader, say, app) {
  const what = presses(reader, say), rest = ofTheRest(reader.rests, say);
  const asks = html`<h2 data-key="when">${say.back("when")}</h2>${times(reader, say)}<p class="waits" data-key="waits">${say.back("waits")}</p>`;
  return frame({
    kind: "home",
    crown: crown({ row: top(reader, say, app), more: head(reader, say) }),
    field: field(nights(reader, say)),
    wall: html`${rest ? html`<p class="of-the-rest" data-key="rest">${rest}</p>` : asks}${notice(reader, say)}${what && foot(what)}${toHerClub(reader, say)}`,
    tabs: places(reader.cards, say, "book"),
  });
}
