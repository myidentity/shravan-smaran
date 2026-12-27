// The club's page of a club that writes (5-01): who has written after a night, closed until this reader has finished it, and the one thing to do. It has no day, no hour and
// nowhere to come in. What the server says of it: `state.page.nights`, server/MESSAGES.md. Before she has finished it says who has written, and nothing else.

import { draw } from "../../alone/parts.js";
import { button, field, foot, frame, minutesLeft, notice, pair, seeking } from "../../alone/screens/frame.js";
import { places } from "../../cards/foot.js";
import { html } from "../../html.js";
import { moonName, nightName } from "../../night.js";
import { mayBeFound } from "../../together/doors.js";
import { nameOf } from "../../together/people.js";
import { asReader } from "../../together/reader.js";
import { beginNight, everybody, invitation, known, nameAndWayOut, nightHere, ofWords, readOn, standing } from "../../together/screens/club_page.js";
import { wholeMinutes } from "../../together/screens/parts.js";
import { closedLetter, letterToCome, openLetter } from "../drawings.js";
import { after, hasFinished } from "../nights.js";
import { steps } from "./steps.js";

const NAMED = 4; // so many letters have room for a name under them; of more only their stamps are seen
const MOST_HUNG = 12; // as many as a club has people. More have written only where some have left it since: their letters are found when they are opened
const LONG = 52; // letters of a headline: more than this is set smaller
const FEW = 5; // others who stand in one row

export function writingClub(club, say) {
  const { people, mine } = known(club);
  const about = concerns(club);
  const { head: [first, under], shown, opens = false } = whatStandsThere(club, about, say);
  const { main, plain = null, isShort = false } = whatToDo(club, about, shown[0].night, say);
  const { send, quiet } = invitation(club, say);
  const beside = plain && (send || quiet) ? ofWords(send || quiet, plain) : plain || send;
  const isPlain = shown.length === 1 && shown[0].night === standing(club).night; // else each night has its name beside its letters, and no sun behind that
  return frame({
    kind: ["our-club rosy writes", club.you.inviter && "led", people.length > FEW && "crowd-of-it", plain && "two-things", isAlone(club) && "by-herself"].filter(Boolean).join(" "),
    crown: crown(club, say, [first, isAlone(club) ? say.open_club("only_you_are_in") : under]),
    field: field(html`${isPlain && !shown[0].row && draw("view", "low", "bare")}${inTheTree(club, shown, isPlain, say)}`),
    wall: html`${everybody(club, say, people, mine, { kind: people.length <= FEW ? "one-row" : "", below: theWay(club, about, say) })}${
      club.connection.isDark ? html`<p class="meta" data-key="meta">${seeking(say)}</p>` : opens && html`<p class="opens" data-key="opens">${say.letters("it_opens")}</p>`}${
      notice(asReader(club), say, { dark: false })}${send && !plain && isShort ? foot(pair(send, main)) : foot(beside, main)}${atTheFoot(club, !plain && quiet, say)}`,
    tabs: places(club.cards, say, "club"),
  });
}

/** Under the presses: in a club by invitation, that nobody else reads what is written there; and beside it, small, the invitation, once somebody has come. Where a second press
 * stands over the main one, the invitation is beside that: as small, and the letters keep their room. */
function atTheFoot(club, quiet, say) {
  if (mayBeFound(club)) return quiet;
  return html`<div class="who-reads" data-key="who-reads"><p>${say.letters("who_reads")}</p>${quiet}</div>`;
}

/** Whether whoever came into a club that anybody may find has nobody else in it: then nothing is said of the others that takes them for being there. Whoever started it knows that. */
const isAlone = (club) => mayBeFound(club) && !club.you.inviter && !club.replaced && Boolean(club.state.page) && known(club).people.length === 0;

/** The number of the night that concerns her now, on which the main press and the three steps are: the one she stands in. When she has finished it and may begin the next, it is the next: but
 * first comes what somebody has written to her that is new, and while her own words are missing, whoever can read them already. A page that a newer one has replaced knows nothing of the others. */
function concerns(club) {
  const { night, mine, begins } = standing(club);
  if (mine !== "finished" || !begins || club.replaced) return night;
  const { nights, people } = known(club), row = after(nights, night);
  const areWaitedFor = !row?.you && (row?.wrote.length > 0 || people.some((one) => hasFinished({ night: one.night, stage: one.far }, night)));
  return areWaitedFor || row?.new ? night : begins;
}

const hasRead = (club, night) => hasFinished({ night: standing(club).night, stage: standing(club).mine }, night);

/** The headline, and the letters in the tree: [{night, row, pen}], the newest night first. `row`: null where one is still to come; `pen`: she can write it now. `opens`: that the newest are closed is
 * said, where the presses leave room for it. */
function whatStandsThere(club, about, say) {
  const { nights = [] } = known(club), newest = nights.at(-1);
  const isOver = hasRead(club, about);
  const rows = nights.map((row) => ({ night: row.night, row })).reverse();
  if (club.replaced) return { head: [afterNight(say, standing(club).night)], shown: [{ night: about, row: null, pen: isOver }] }; // it is told nothing of the others any more
  if (newest && !(isOver && newest.night < about)) {
    const head = newest.wrote.length ? [whoWrote(newest.wrote, say)] : say.letters("only_you");
    return { head, shown: rows, opens: !newest.open && (stands(club) !== "not_begun" || !club.you.inviter) };
  }
  const canWrite = isOver || about > 1; // nobody has written after the first night either: she still can
  return { head: canWrite ? say.letters("nobody") : [say.letters("finish_first")], shown: [{ night: isOver ? about : 1, row: null, pen: canWrite }, ...rows] };
}

/** The main press is on the night that concerns her. `plain`, with two nights: the other thing that she can do. `seen`: the night of which the headline speaks: letters after another one are called
 * by its name. */
function whatToDo(club, about, seen, say) {
  const { nights = [] } = known(club), { night, begins } = standing(club);
  const see = (row, kind) => button({ press: "letters", value: row.night, sign: "next", kind, last: true, word: row.night !== seen
    ? say.letters("see_night", { night: nightName(say, row.night) }) : say.letters(row.wrote.length ? "see_theirs" : "see_yours") });
  const write = (number, kind) => button({ press: "write", value: number, sign: "pen", word: say.letters("write"), kind });
  const lettersAfter = (number, kind) => (after(nights, number) ? see(after(nights, number), kind) : write(number, kind));
  if (!hasRead(club, about)) {
    const isTheFirst = stands(club) === "not_begun";
    // "Read to Milestone One" is too long to stand beside the invitation; where somebody has written, the sentence that it is closed gives its room for that
    const word = about === begins ? beginNight(begins, say) : isTheFirst ? say.letters("step.read", { night: nightName(say) }) : say.letters("read_on");
    const plain = about > 1 && !club.replaced && (after(nights, about - 1) || !nights.length) && lettersAfter(about - 1, "plain");
    return { main: readOn(say, "main", word), plain, isShort: !isTheFirst };
  }
  const older = nights.filter((row) => row.night < about && row.open).at(-1);
  const plain = about === night && begins && !club.replaced ? readOn(say, "plain", beginNight(begins, say)) : older && see(older, "plain");
  return { main: lettersAfter(about, "main"), plain };
}

/** How far she is in the night in which she stands, also on a page that a newer one has replaced. */
const stands = (club) => standing(club).mine;

/** The three steps of the night that concerns her, and which of them is hers. How long one is that she has not opened is not told here. */
function theWay(club, about, say) {
  const { night, mine } = standing(club), lines = nightHere(club), row = after(known(club).nights, about);
  const left = about === night && (mine === "not_begun" ? wholeMinutes(lines, say) : minutesLeft({ night: lines, line: club.you.line }, say));
  return steps({ night: about, hasRead: hasRead(club, about), left, hasWritten: Boolean(row?.you), theirs: Boolean(row?.wrote.length) }, say);
}

export const afterNight = (say, number) => say.letters("after_night", { night: nightName(say, number) });
/** The same over the letters in the tree, where a few letters have room: "After Two". */
const onTheTree = (say, number) => html`<h2 aria-label="${afterNight(say, number)}">${say.letters("after_night", { night: moonName(say, number) })}</h2>`;

const crown = (club, say, [first, under]) => html`<header class="crown told-first" data-key="crown">${draw("edge")}${draw("leaves")}${nameAndWayOut(club, say)}
  <div class="promise-box" data-key="head"><h1 class="promise ${first.length > LONG && "long-name"}">${first}</h1>${under && html`<p>${under}</p>`}</div></header>`;

/** Up to three by their names, and of more how many. */
function whoWrote(people, say) {
  const [a, b, c] = people.map((one) => nameOf(one, say));
  if (people.length <= 3) return say.letters(`wrote.${["one", "two", "three"][people.length - 1]}`, { a, b, c });
  const n = say.letters("so_many")[people.length - 2];
  return n ? say.letters("wrote.more", { a, b, n }) : say.letters("wrote.many", { a, b });
}

// ---- the letters in the tree: a list of nights. Of several the newest is seen first, and a move of the finger brings the one before it

function inTheTree(club, shown, isPlain, say) {
  return html`<ol class="of-nights ${!isPlain && "named"} ${shown.length > 1 && "several"}" data-key="nights">${shown.map(({ night, row, pen }) => (row ? ofANight(row, club, say) : toCome(night, pen, say)))}</ol>`;
}

const toCome = (night, pen, say) => html`<li data-key="${night} to come">${onTheTree(say, night)}<ul class="hang-letters"><li data-key="none">${letterToCome(pen && "pen")}</li></ul></li>`;

function ofANight({ night, open, you, wrote }, club, say) {
  const all = [...wrote.map((one, k) => ofAWriter(one, k, open, say)), open && you && hers(club, wrote.length, say)].filter(Boolean).slice(-MOST_HUNG);
  const kind = [open && "are-open", all.length > NAMED && "of-many"].filter(Boolean).join(" ");
  return html`<li data-key="${night}">${onTheTree(say, night)}<ul class="hang-letters ${kind}" style="--so-many:${all.length}" aria-label="${say.letters("label.who_wrote")}">${all}</ul></li>`;
}

const hangs = (key, k, label, drawn, name) => html`<li style="--k:${k}" data-key="${key}" aria-label="${label}">${drawn}<span class="its-name">${name}</span></li>`;
const hers = (club, k, say) => hangs("mine", k, say.letters("label.yours"), openLetter(club.you.colour), say("you"));

function ofAWriter(writer, k, isOpen, say) {
  const name = nameOf(writer, say);
  return hangs(`${writer.colour} ${writer.name}`, k, say.letters(isOpen ? "label.open" : "label.closed", { name }), (isOpen ? openLetter : closedLetter)(writer.colour), name);
}
