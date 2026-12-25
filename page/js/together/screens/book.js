// The book is read to all, each in their own language; or it stands still for this reader alone. Whoever wants to talk has the wall under it.

import { html } from "../../html.js";
import { leaf, words } from "../../alone/screens/book.js";
import { along, andThen, button, crown, foot, frame, lean, notice, pair, share } from "../../alone/screens/frame.js";
import { figure } from "../figures.js";
import { dots, inTheBook, inWords, nameOf, shoulders, tilt } from "../people.js";
import { asReader } from "../reader.js";
import { invitation } from "../talk/screens.js";
import { enough, meta, top } from "./parts.js";

const BENCH = 4; // so many names have room in one row
const LISTENS = [["closed", "phones"], ["up", "phones"], ["phones"]]; // nobody listens like the others
const listens = (one, k) => (one.place === "reading" ? LISTENS[k % LISTENS.length] : one.place === "ended" ? ["closed"] : []);

const ask = (say, word = say("ask_for_me"), more = {}) => button({ press: "ask", sign: "mic", word, lit: true, ...more });

export function listening(club, say) {
  const { held, state } = club;
  const asked = invitation(club, say);
  const others = inTheBook(club);
  const stop = state.may_discuss
    ? button({ press: "discuss", sign: "stop", word: say("stop_and_talk"), kind: "main" })
    : button({ press: "pause", sign: "stop", word: say("stop"), kind: "main" });
  const mine = !state.enough && ask(say, say(others.length ? "ask_for_me" : "ask"), { kind: "plain long" });
  const forMe = state.may_discuss && button({ press: "pause", sign: "hold", label: say("label.stop_for_me"), kind: "quiet hold" });
  const presses = held
    ? foot(button({ press: "listen", sign: "play", word: say("tap_to_listen"), kind: "main big" }))
    : foot(mine && forMe ? pair(mine, forMe) : mine || forMe, stop);
  return book(club, say, {
    asked, others, still: held,
    field: words(asReader(club), others.length && !asked ? "with-friends" : "with-reader", under(asked, others)),
    wall: html`${people(club, say, others)}${bar(club, say, others)}${state.enough ? enough(say) : meta(club, say, { kind: others.length >= BENCH && "tall" })}
      ${notice(asReader(club), say, { dark: state.enough })}${presses}`,
  });
}

export function stopped(club, say) {
  const { state, you } = club;
  const asked = invitation(club, say);
  const others = inTheBook(club);
  const talk = state.may_discuss && button({ press: "discuss", word: say("stop_and_talk"), kind: "quiet" });
  // beside the other press the longer word has no room in Kannada
  const mine = !state.enough && ask(say, say(!others.length || (talk && you.language === "kn") ? "ask" : "ask_for_me"), { lit: false });
  return book(club, say, {
    asked, others, still: true, kind: "on-with-it",
    field: leaf(asReader(club), say, under(asked, others)),
    wall: html`${people(club, say, others, [])}${bar(club, say, others)}${state.enough ? enough(say) : meta(club, say)}
      ${notice(asReader(club), say, { dark: state.enough })}${foot(mine && talk ? pair(mine, talk) : mine || talk, andThen(say))}`,
  });
}

/** `asked`: the whole inside of the wall belongs to whoever wants to talk. */
const book = (club, say, { asked, others, still, kind = "", field, wall }) => frame({
  kind: `evening seats ${kind} ${asked ? "invited" : others.length >= BENCH ? "crowd-listens" : ""}`,
  crown: crown({ voice: "wide", still, row: top(club, say) }),
  field,
  wall: asked || wall,
});

/** What the room for the words depends on (fits.js). */
const under = (asked, others) => (asked ? "asked" : Math.min(others.length, BENCH));

/** This reader first, with the others who have the book now. */
function people(club, say, others, mine = LISTENS[0]) {
  const { you } = club;
  if (!others.length) return lean(figure(you.colour, ...mine), `--part:${share(asReader(club))};--wide:min(122px, 16dvh)`, "at");
  if (others.length >= BENCH) return shoulders([you, ...others], (one, k) => (one === you ? mine : listens(one, k)));
  return html`<ul class="bench listening" aria-hidden="true" data-key="bench"><li data-key="${you.id}" style="${tilt(0)}">${figure(you.colour, ...mine)}<b><span class="its-name">${say("you")}</span></b></li>${
    others.map((one, k) => html`<li data-key="${one.id}" style="${tilt(k + 1)}">${figure(one.colour, ...listens(one, k + 1))}<b><i class="of-figure" style="--of:var(--figure-${
      one.colour % 12})"></i><span class="its-name">${nameOf(one, say)}</span></b></li>`)}</ul>`;
}

/** Where everybody is: this reader's place is the lamp on the bar, the others are dots over it. It is read out in words, with every name. */
function bar(club, say, others) {
  const said = others.length ? inWords(club, others, say) : say("label.so_far");
  return html`<div class="progress ${others.length >= BENCH && "crowded-bar"}" role="img" aria-label="${said}" data-key="progress">${
    along(asReader(club), club.night && dots(club, others))}</div>`;
}
