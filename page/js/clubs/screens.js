// The screens of the shelf of clubs: the place where one says what kind of club would suit; the evening of the three puppets and the clubs, each on its board; what comes of an asking; the sheet of one club;
// and that it is not there any more.

import { draw } from "../alone/parts.js";
import { back, book, button, crown, field, foot, frame, lean, noMic, notice, together } from "../alone/screens/frame.js";
import { html } from "../html.js";
import { herClub } from "../keep.js";
import { nightName } from "../night.js";
import { puppet } from "../open_evening/puppets.js";
import { startAClub } from "../open_evening/screens/first.js";
import { halves, THREE } from "../open_evening/screens/parts.js";
import { aloud, asks, examples, isHeard, looksAlong, sentence, title } from "../shelf/field.js";
import { free, way } from "../starting/drawings.js";
import { asWritten } from "./written.js";

const LONG = 20; // letters of a club's name: more than this is set smaller on its board

/** `evening`: the page of `/club` (`../open_evening/model.js`), whose `clubs` is the shelf. */
export function screen(evening, say, app) {
  const { clubs } = evening;
  if (clubs.one) return clubs.no === "gone" ? gone(say) : sheet(clubs.one, evening, say, app);
  return PHASES[clubs.phase](evening, say);
}

// ---- a club on its board

const wayOf = ({ kind }, say) => say.starting("ways")[kind][0];
/** Null where nobody there has chosen one. */
function readIn({ languages }, say) {
  const [one, other] = languages.map((code) => say("languages")[code]);
  return other ? say.clubs("and", { one, other }) : one ?? null;
}
/** Of a club in which nobody is, in words that hold where nobody has ever been and where everybody has left. */
const nobody = (say) => say.clubs("empty")[0];
const byUs = (club, say) => club.ours && html`<span class="by-us">${say.clubs("by_us")}</span>`;
function own(text, kind) {
  const { language, words } = asWritten(text);
  return html`<span class="${kind} own" lang="${language}">${words}</span>`;
}

/** All of it is one press, which opens its sheet. `why`: what speaks for it where it was asked for, in the place of its starter's sentence; it may be that very sentence. */
function board(club, say, why = null) {
  const isTheirs = why === null || why === (club.written ?? club.about);
  const label = [club.name, isTheirs ? club.about : why, wayOf(club, say), readIn(club, say), nightName(say, club.night), club.ours && say.clubs("by_us"), club.empty && nobody(say)].filter(Boolean).map((one) => one.replace(/[.।\s]+$/, "")).join(". ");
  return html`<li data-key="${club.id}"><button type="button" class="its-club" data-press="one_club" data-value="${club.id}" aria-label="${label}">${way(club.kind)}<span class="word-on">${
    own(club.name, "club-name")}${isTheirs ? club.about && own(club.about, "its-words") : html`<span class="reason">${why}</span>`}<span class="in-its-way">${wayOf(club, say)}</span><span class="of-it">${
    readIn(club, say) && html`<span>${readIn(club, say)}</span> `}<span>${nightName(say, club.night)}</span></span>${byUs(club, say)}${club.empty && html`<span class="nobody-in-it">${nobody(say)}</span>`}</span>${draw("sign", "next")}</button></li>`;
}

/** The first row. Wherever one of the three is to be seen it says that the app plays them. */
function theEvening({ visit }, say) {
  if (visit.over && !visit.open) return html`<li class="the-evening is-over" data-key="evening"><p role="status">${halves(say.evening("over_today"))[0]}</p></li>`;
  const [all, real] = say.evening("not_real");
  return html`<li class="the-evening" data-key="evening"><ul class="puppets" aria-hidden="true">${THREE.map((number) => html`<li data-key="${number}">${puppet(number)}</li>`)}</ul><div class="word-on"><h2>${
    together(say.evening("title"), 2)}</h2><p>${all}</p><p>${real}</p>${button({ press: "join_now", sign: "play", word: say.evening("join"), kind: "main" })}</div></li>`;
}

const hung = (say, rows, kind = "") => html`<ul class="clubs-hung ${kind}" aria-label="${say.clubs("label.clubs")}" data-key="clubs">${rows}</ul>`;
const allOfThem = (evening, say) => hung(say, [evening.clubs.hasEvening && theEvening(evening, say), ...evening.clubs.clubs.map((club) => board(club, say))]);

// ---- the place where one asks

const itsField = ({ clubs }, say) => asks(clubs, say, { what: say.clubs("suits"), ask: say.clubs("ask"), within: true });
const top = (row) => html`<div class="row" data-key="row">${row}</div>`;
const out = (say, does) => top(html`${back(say, "whole_shelf")}<div class="choice" data-key="does">${button(does)}</div>`);

/** All of it is moved by the finger; the tree's edge stays at the top, and at the foot, always in sight, "Start a club of your own". `leads`: it is the one thing to do now. */
function whole(evening, say, head, below, leads = false) {
  const { trouble, connection } = evening;
  return html`<main class="phone on-shelf of-clubs"><div class="rolls" data-key="rolls"><header class="crown" data-key="crown">${head}</header><div class="bough" data-key="bough">${draw("edge")}</div>${
    below}</div><section class="wall at-foot" data-key="wall">${notice({ trouble, server: connection }, say)}${foot(startAClub(evening, say, leads ? "main" : "plain"))}</section></main>`;
}

const all = (evening, say) => (evening.clubs.clubs.length === 0 ? none(evening, say) : whole(evening, say, html`${top(html`${back(say, "back")}${title(say.evening("nobody"))}`)}${
  evening.clubs.canBeAsked && html`${itsField(evening, say)}${examples(evening.clubs)}`}`, allOfThem(evening, say)));

/** Whoever is in a club starts none, and finds no other: the way to theirs, where this phone can open it. */
const toHers = ({ visit }, say) => visit.club && herClub() !== null && button({ press: "to_her_club", sign: "club", word: say.starting("to_club", { club: visit.club.name }), kind: "main" });

/** No club stands there for her, and no evening: she can start one, or is in one. */
function none(evening, say) {
  const { visit, trouble, connection } = evening;
  const words = visit.club ? say.starting("in_club", { club: visit.club.name }) : say.evening("nobody");
  return frame({
    kind: "rosy",
    crown: crown({ row: back(say, "back"), more: html`${draw("leaves")}<div class="promise-box"><h1 class="saying-first">${together(words, 2)}</h1></div>` }),
    field: field(draw("view")),
    wall: html`${notice({ trouble, server: connection }, say)}${foot(startAClub(evening, say, "main") || toHers(evening, say))}`,
  });
}

const hears = (evening, say) => whole(evening, say, html`${top(html`${back(say, "whole_shelf")}${title(say.clubs("suits"))}`)}${isHeard(evening.clubs, say)}${examples(evening.clubs)}`, allOfThem(evening, say));

const looks = (evening, say) => whole(evening, say, html`${out(say, { press: "whole_shelf", sign: "stop", word: say("stop") })}${itsField(evening, say)}${looksAlong(say.clubs("looks"))}`, allOfThem(evening, say));

const found = (evening, say) => whole(evening, say, html`${out(say, { press: "whole_shelf", word: say.clubs("all") })}${itsField(evening, say)}`,
  hung(say, evening.clubs.found.map(({ book: club, why }) => board(club, say, why)), "three-of-them"));

/** A sentence over the whole shelf. `does`: the press in words. Where nothing can be asked any more there is no field. */
const says = (words, does, leads = false) => (evening, say) =>
  whole(evening, say, html`${out(say, does(say, evening.clubs))}${evening.clubs.canBeAsked && itsField(evening, say)}${sentence(...[words(say)].flat())}`, allOfThem(evening, say), leads);

const nothing = says((say) => say.clubs("nothing"), (say) => ({ press: "ask_anew", word: say("ask_more") }), true);
const late = says((say) => say.shelf("too_long"), (say, { words }) => (words.trim() ? { press: "ask_shelf", sign: "again", word: say("again") } : aloud(say)));
const enough = says((say) => say.clubs("enough"), (say) => ({ press: "whole_shelf", word: say.clubs("all") }));
/** As at the shelf of books. */
const refused = (evening, say) => whole(evening, say, html`${out(say, { press: "type_shelf", sign: "pen", word: say("type_instead") })}${itsField(evening, say)}${noMic(evening.clubs.mic.why, say)}`, allOfThem(evening, say));
const unheard = says((say) => say("not_heard_you"), aloud);

const PHASES = { whole: all, hears, looks, found, nothing, late, enough, refused, unheard };

// ---- the sheet of one club

const toTheClubs = (say) => button({ press: "back_to_clubs", word: say.clubs("back"), kind: "main" });

/** Why she cannot come along, in one sentence; where a second press would not mend it, the press leads back. */
function comes({ clubs, connection }, say) {
  const no = { day: () => say.letters("all_today"), in_club: () => say.starting("why.in_club") }[clubs.no];
  if (no) return html`<p class="notice" role="status" data-key="notice">${no()}</p>${foot(toTheClubs(say))}`;
  return html`${notice({ trouble: clubs.no !== null, server: connection }, say)}${foot(button({ press: "come_along", word: say.clubs("come_along"), kind: "main" }))}`;
}

/** Its name on the board on which a club's name always hangs, a place kept free, the book that is read, and what one will meet there. */
function sheet(club, evening, say, app) {
  const words = club.about && asWritten(club.about);
  return frame({
    kind: "rosy one-club",
    crown: crown({ row: back(say, "back_to_clubs") }),
    field: field(html`${draw("view", "low", "bare")}<p class="plank ${club.name.length > LONG && "long-name"}" data-key="plank">${own(club.name, "club-name")}${byUs(club, say)}</p>`),
    wall: html`${lean(html`${free()}<b class="its-place">${say.clubs("a_place")}</b>`, "left:34px;--wide:min(112px, 14dvh)")}${book(say, app, "--wide:min(104px, 13dvh);right:40px")}
      ${words && html`<p class="its-words own" lang="${words.language}" data-key="about">${words.words}</p>`}<p class="meta" data-key="of-it"><span>${readIn(club, say)}</span><b>${nightName(say, club.night)}</b></p>
      <div class="its-way" data-key="way">${way(club.kind)}<p><b>${wayOf(club, say)}</b><span>${say.clubs(`in_it.${club.kind}`)}</span></p></div>
      ${club.empty && html`<p class="nobody-in-it" data-key="empty">${say.clubs("empty").join(" ")}</p>`}<p class="anybody-reads" data-key="anybody">${say.clubs("anybody_reads")} ${say.clubs("can_leave")}</p>${comes(evening, say)}`,
  });
}

const gone = (say) => frame({
  kind: "rosy",
  crown: crown({ row: back(say, "back_to_clubs"), more: html`${draw("leaves")}<div class="promise-box"><h1 class="saying-first" role="status">${together(say.clubs("gone"), 2)}</h1></div>` }),
  field: field(draw("view")),
  wall: foot(toTheClubs(say)),
});
