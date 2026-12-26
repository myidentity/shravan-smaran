// The club's page of a club that writes (5-01): who has written after a night, closed until this reader has finished it, and the one thing to do. It has no day, no hour and
// nowhere to come in. What the server says of it: `state.page.nights`, server/MESSAGES.md. Before she has finished it says who has written, and nothing else.

import { draw } from "../../alone/parts.js";
import { button, field, foot, frame, minutesLeft, notice, pair, seeking } from "../../alone/screens/frame.js";
import { places } from "../../cards/foot.js";
import { html } from "../../html.js";
import { nightName } from "../../night.js";
import { nameOf } from "../../together/people.js";
import { asReader } from "../../together/reader.js";
import { everybody, known, nameAndWayOut } from "../../together/screens/club_page.js";
import { wholeMinutes } from "../../together/screens/parts.js";
import { closedLetter, letterToCome, openLetter } from "../drawings.js";
import { steps } from "./steps.js";

const NAMED = 4; // so many letters have room for a name under them; of more only their stamps are seen
const MOST_HUNG = 12; // as many as a club has people. More have written only where some have left it since: their letters are found when they are opened
const LONG = 52; // letters of a headline: more than this is set smaller
const FEW = 5; // others who stand in one row

export function writingClub(club, say) {
  const { people, mine } = known(club);
  const { head, hung = null, isFree = "", opens = false, main, isShort = false } = now(club, say);
  const send = club.you.inviter && button({ press: "invite", sign: "give", word: say.starting("send") });
  return frame({
    kind: ["our-club rosy writes", club.you.inviter && "led", people.length > FEW && "crowd-of-it"].filter(Boolean).join(" "),
    crown: crown(club, say, head),
    field: field(html`${!hung && draw("view", "low", "bare")}<ol class="of-nights" data-key="nights">${hung ?? html`<li data-key="none"><ul class="hang-letters"><li data-key="none">${letterToCome(isFree)}</li></ul></li>`}</ol>`),
    wall: html`${everybody(club, say, people, mine, { kind: people.length <= FEW ? "one-row" : "", below: theWay(club, say) })}${
      club.connection.isDark ? html`<p class="meta" data-key="meta">${seeking(say)}</p>` : opens && html`<p class="opens" data-key="opens">${say.letters("it_opens")}</p>`}${
      notice(asReader(club), say, { dark: false })}${send && isShort ? foot(pair(send, main)) : foot(send, main)}`,
    tabs: places(club.cards, say, "club"),
  });
}

/** What stands there now. The main press belongs to the newest night. */
function now(club, say) {
  const { nights = [], mine } = known(club);
  const night = nights.at(-1);
  const see = (key) => button({ press: "letters", value: night.night, sign: "next", word: say.letters(key), kind: "main", last: true });
  const begun = stands(club) !== "not_begun";
  // "Read Night One" is too long to stand beside the invitation; where somebody has written, the sentence that it is closed gives its room for that
  const onward = { main: button({ press: "read_on", sign: "play", word: begun ? say.letters("read_on") : say.letters("step.read", { night: nightName(say) }), kind: "main", last: true }), isShort: begun };
  if (night?.wrote.length) {
    const about = { head: [whoWrote(night.wrote, say)], hung: nights.map((one) => ofANight(one, club, say)) };
    return night.open ? { ...about, main: see("see_theirs") } : { ...about, opens: begun || !club.you.inviter, ...onward };
  }
  if (night?.you && night.open) return { head: say.letters("only_you"), hung: nights.map((one) => ofANight(one, club, say)), main: see("see_yours") };
  const write = { isFree: "pen", main: button({ press: "write", sign: "pen", word: say.letters("write"), kind: "main" }) };
  if (club.replaced) return { head: [afterNight(say)], ...(stands(club) === "finished" ? write : onward) }; // it is told nothing of the others any more
  return mine === "finished" ? { head: say.letters("nobody"), ...write } : { head: [say.letters("finish_first")], ...onward };
}

/** Where she is in the night. A page that a newer one has replaced is told nothing more: there she stands where she stood. */
const stands = (club) => (club.replaced ? club.page?.mine : known(club).mine);

/** The three steps, and which of them is hers. */
function theWay(club, say) {
  const night = known(club).nights?.at(-1);
  const left = stands(club) === "not_begun" ? wholeMinutes(club.night, say) : minutesLeft({ night: club.night, line: club.you.line }, say);
  return steps({ hasRead: stands(club) === "finished", left, hasWritten: Boolean(night?.you), theirs: Boolean(night?.wrote.length) }, say);
}

export const afterNight = (say) => say.letters("after_night", { night: nightName(say) });

const crown = (club, say, [first, under]) => html`<header class="crown told-first" data-key="crown">${draw("edge")}${draw("leaves")}${nameAndWayOut(club, say)}
  <div class="promise-box" data-key="head"><h1 class="promise ${first.length > LONG && "long-name"}">${first}</h1>${under && html`<p>${under}</p>`}</div></header>`;

/** Up to three by their names, and of more how many. */
function whoWrote(people, say) {
  const [a, b, c] = people.map((one) => nameOf(one, say));
  if (people.length <= 3) return say.letters(`wrote.${["one", "two", "three"][people.length - 1]}`, { a, b, c });
  const n = say.letters("so_many")[people.length - 2];
  return n ? say.letters("wrote.more", { a, b, n }) : say.letters("wrote.many", { a, b });
}

// ---- the letters in the tree: a list of nights, today of one

function ofANight({ night, open, you, wrote }, club, say) {
  const all = [...wrote.map((one, k) => ofAWriter(one, k, open, say)), open && you && hers(club, wrote.length, say)].filter(Boolean).slice(-MOST_HUNG);
  const kind = [open && "are-open", all.length > NAMED && "of-many"].filter(Boolean).join(" ");
  return html`<li data-key="${night}"><h2>${afterNight(say)}</h2><ul class="hang-letters ${kind}" style="--so-many:${all.length}" aria-label="${say.letters("label.who_wrote")}">${all}</ul></li>`;
}

const hangs = (key, k, label, drawn, name) => html`<li style="--k:${k}" data-key="${key}" aria-label="${label}">${drawn}<span class="its-name">${name}</span></li>`;
const hers = (club, k, say) => hangs("mine", k, say.letters("label.yours"), openLetter(club.you.colour), say("you"));

function ofAWriter(writer, k, isOpen, say) {
  const name = nameOf(writer, say);
  return hangs(`${writer.colour} ${writer.name}`, k, say.letters(isOpen ? "label.open" : "label.closed", { name }), (isOpen ? openLetter : closedLetter)(writer.colour), name);
}
