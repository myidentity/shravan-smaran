// The book is read to all, each in their own language; or it stands still for this reader alone. It stands on its own sheet: their sentence, the
// picture of its moment, and on the panel under it who listens, how far each of them is, and the presses, or whoever wants to talk.

import { html } from "../../html.js";
import { levelOf } from "../../alone/fits.js";
import { along, andThen, button, foot, notice, pair } from "../../alone/screens/frame.js";
import { moment, paper, told } from "../../alone/screens/sheet.js";
import { CROWDED, dots, inTheBook, inWords, who } from "../people.js";
import { asReader } from "../reader.js";
import { invitation } from "../talk/screens.js";
import { enough, meta, onPaper } from "./parts.js";

const ask = (say, word = say("ask_for_me"), more = {}) => button({ press: "ask", sign: "mic", word, lit: true, ...more });

export function listening(club, say) {
  const { held, state } = club;
  const others = inTheBook(club);
  const stop = state.may_discuss
    ? button({ press: "discuss", sign: "stop", word: say("stop_and_talk"), kind: "main" })
    : button({ press: "pause", sign: "stop", word: say("stop"), kind: "main" });
  const mine = !state.enough && ask(say, say(others.length ? "ask_for_me" : "ask"));
  const forMe = state.may_discuss && button({ press: "pause", sign: "hold", label: say("label.stop_for_me"), kind: "quiet hold" });
  // no `pair` here: so "Ask" is another button than that of the stopped book, and the second tap of a double one on "And then?" does not press it (guard.js)
  const presses = held
    ? foot(button({ press: "listen", sign: "play", word: say("tap_to_listen"), kind: "main big" }))
    : html`<nav class="foot ${mine && forMe && "talks"}" data-key="foot">${mine}${forMe}${stop}</nav>`;
  return book(club, say, { others, voice: held ? "stands" : "heard", words: told, presses });
}

export function stopped(club, say) {
  const { state, you } = club;
  const others = inTheBook(club);
  const talk = state.may_discuss && button({ press: "discuss", word: say("stop_and_talk"), kind: "quiet" });
  // beside the other press the longer word has no room in Kannada
  const mine = !state.enough && ask(say, say(!others.length || (talk && you.language === "kn") ? "ask" : "ask_for_me"), { lit: false });
  return book(club, say, {
    others, voice: "stands", words: (reader, below) => kept(reader, say, below),
    presses: foot(mine && talk ? pair(mine, talk) : mine || talk, andThen(say)),
  });
}

/** `words`: the sentence and its picture, for a reader and for what the room under them depends on (fits.js). Whoever wants to talk has the
 * whole inside of the panel. */
function book(club, say, { others, voice, words, presses }) {
  const reader = asReader(club);
  const asked = invitation(club, say);
  const { enough: isEnough, may_discuss: may } = club.state;
  const below = asked ? "asked" : [others.length, isEnough, may, club.held, reader.notice].join(" ");
  return paper({
    row: onPaper(club, say, voice),
    field: words(reader, below),
    wall: asked || html`${others.length > 0 && who(club, others, say)}${bar(club, say, others)}${isEnough ? enough(say) : meta(club, say)}
      ${notice(reader, say, { dark: isEnough })}${presses}`,
  });
}

/** The sentence at which this reader has stopped, as large as when it is read; that its place is kept stands where the one before it stood. */
function kept(reader, say, below) {
  const { night, line, language } = reader;
  const scene = moment(reader);
  const key = `kept ${language} ${line} ${innerWidth} ${innerHeight} ${below}`;
  const level = levelOf(key);
  const [one, two] = say("stopped");
  return html`<section class="field words fits-${level}" data-fits="${key}" data-key="field"><p class="place-kept" role="status" data-key="kept"><b>${one}</b><span>${two}</span></p>
    ${night && html`<p class="now" data-key="${line}" aria-current="true"><b>${night.text(line)}</b></p>`}${
    level === 0 && night?.has(line + 1) && html`<p class="after" data-key="${line + 1}">${night.text(line + 1)}</p>`}</section>${scene}`;
}

/** Where everybody is: this reader's place is the lamp on the bar, the others are dots over it. It is read out in words, with every name. */
function bar(club, say, others) {
  const said = others.length ? inWords(club, others, say) : say("label.so_far");
  return html`<div class="progress ${others.length >= CROWDED && "crowded-bar"}" role="img" aria-label="${said}" data-key="progress">${
    along(asReader(club), club.night && dots(club, others))}</div>`;
}
