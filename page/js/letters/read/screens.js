// What they wrote after a night (5-02): the oldest first, each in the reader's language with the writer's own words open under it. A letter stands here only as long as the
// server's last word (`club.letters.told`) has it, and it is never empty and never an error.

import { draw } from "../../alone/parts.js";
import { back, button, crown, field, foot, frame, pair } from "../../alone/screens/frame.js";
import { html } from "../../html.js";
import { figure } from "../../together/figures.js";
import { nameOf, tilt } from "../../together/people.js";
import { clubPage } from "../../together/screens/club_page.js";
import { wrongNow } from "../../together/screens/parts.js";
import { letterToCome } from "../drawings.js";
import { afterNight } from "./club_page.js";
import { waitsLong } from "./waits.js";

export function letters(club, say) {
  const { told, asked } = club.letters;
  if (!told || club.replaced) return clubPage(club, say); // they have not come yet, or are not told to this page any more
  if (told.letters.length === 0) return noneLeft(club, say);
  return frame({
    kind: `sunny reading-letters ${asked === null ? "" : "is-asking"}`,
    crown: crown({ row: top(club, say) }),
    field: field(html`<ol class="letters" aria-label="${say.letters("label.what_they_wrote")}" data-key="letters">${told.letters.map((one, k) => letter(club, say, one, k))}</ol>`),
    wall: asked === null ? below(club, say) : question(club, say, asked),
  });
}

const top = ({ letters: { told } }, say) => html`${back(say, "letters_shut")}<h1 class="where" data-key="where">${afterNight(say, told.night)}</h1>`;
const below = (club, say) => html`${wrongNow(club, say)}${foot(button({ press: "write", value: club.letters.told.night, sign: "pen", word: say.letters("write"), kind: "main" }))}`;

/** The question stands where the press stood; the letter it is about stays as it is, the others step back. */
const question = (club, say, number) => html`<h2 class="asks-once" role="status" data-key="asks">${say.letters("nobody_can")}</h2>${wrongNow(club, say)}${foot(html`<div class="pair even-pair" data-key="pair">${
  button({ press: "keep_it", word: say.letters("not_now") })}${button({ press: "take_back_sure", value: number, word: say.letters("take_back"), kind: "main" })}</div>`)}`;

/** Whoever wrote has taken it back while she stood here. */
function noneLeft(club, say) {
  const [first, under] = say.letters("nobody");
  return frame({
    kind: "sunny reading-letters none-left",
    crown: crown({ row: top(club, say), more: html`<div class="promise-box" data-key="head"><h2>${first}</h2><p>${under}</p></div>` }),
    field: field(html`${draw("view", "low", "bare")}<ul class="hang-letters" data-key="none"><li>${letterToCome("pen")}</li></ul>`),
    wall: below(club, say),
  });
}

/** Her language is `club.language`. What is written in another one carries its name, or the page would hide it: `[lang]` in css/bench.css. */
function letter(club, say, one, k) {
  const { number, you, own, words, written } = one;
  const name = nameOf(one, say), lang = !own && written !== club.language && written;
  return html`<li class="letter ${you && "is-hers"} ${number === club.letters.asked && "asked-about"}" data-key="${number}" style="${tilt(k)}">${figure(one.colour)}<h2 class="from"><span class="its-name">${you ? say("you") : name}</span></h2>
    ${why(club, say, one, name)}<p class="reads ${lang && "own"}" ${lang && html`lang="${lang}"`} data-key="reads">${words}</p>
    ${own && html`<div class="as-written" data-key="own"><p class="whose-words">${say.letters("own_words", { name })}</p><p class="own" lang="${own.language}">${own.words}</p></div>`}
    ${you && button({ press: "take_back", value: number, word: say.letters("take_back"), kind: "takes-back" })}</li>`;
}

/** Over a letter that is not in her language: that these are the writer's own words, for now or for good. One that comes within two seconds never says it. */
function why(club, say, one, name) {
  const { you, own, written, comes } = one;
  if (you || own || written === club.language || (comes && !waitsLong(one))) return null;
  const words = comes ? say.letters("for_now", { name, language: say.letters("language_name")[club.language] }) : say.letters("as_written", { name });
  return html`<p class="whose-words" role="status" data-key="why">${words}</p>`;
}
