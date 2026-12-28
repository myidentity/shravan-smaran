// What one of the others said aloud, in this reader's language: a leaf under the row of names, with a point up to who said it, the speaker's own words under it, and small what put it across.
// How much of it is seen, and how the people stand meanwhile, is found out by what has room (../../alone/fits.js).

import { levelOf } from "../../alone/fits.js";
import { html } from "../../html.js";
import { figure } from "../figures.js";
import { nameOf } from "../people.js";

const ROWS = 3; // of the line itself: a longer one stands in smaller letters

// How much of it is left out: nothing, what put it across, the speaker's own words too; at last the line itself is scrolled.
const WHOLE = 0, NO_SIGN = 1, ALONE = 2, SCROLLED = 3;

/** While a board hangs: [how much the board gives way (css/talk.css), how much this does]. Of this goes first what can be spared, then what Svaram says stands in smaller letters. No word of
 * Svaram's has to be scrolled before the line itself is. */
const BESIDE_A_BOARD = [...[0, 1, 2, 3].flatMap((board) => [WHOLE, NO_SIGN, ALONE].map((less) => [board, less])), [3, SCROLLED], [4, SCROLLED]];

/** While none hangs: [how the people stand, how much this gives way]. They stand as they did, then as under a board, and at last their names alone are there. */
export const AS_THEY_STOOD = 0, CLOSER = 1, NAMES_ALONE = 2;
const BY_ITSELF = [[AS_THEY_STOOD, WHOLE], [CLOSER, WHOLE], [CLOSER, NO_SIGN], [CLOSER, ALONE], [NAMES_ALONE, ALONE], [NAMES_ALONE, SCROLLED]];

const pick = (steps, key) => steps[levelOf(key, steps.length)];

/** `{level, less}` for a board with this key, where a line stands under it or none does. */
export function sharesWith(across, key) {
  if (!across) return { key, level: levelOf(key), less: WHOLE };
  const both = `${key} ${across.text} ${across.said}`, [level, less] = pick(BESIDE_A_BOARD, both);
  return { key: both, level, less };
}

/** The same where no board hangs, or null where nothing is put across. `stand`: how the people stand. */
export function standsAlone(across, club) {
  if (!across) return null;
  const key = `across ${across.person} ${across.text} ${across.said} ${club.you.language} ${innerWidth} ${innerHeight}`, [stand, less] = pick(BY_ITSELF, key);
  return { key, stand, less };
}

const sign = ({ language }, say) => say("put_across", { language: say("languages")[language] ?? "" });

/** What is seen. Read out it is by `toldOnce`, or it would be there twice. `named`: no point can go up to who said it, so their figure and their name stand there. */
function leaf(across, club, say, { less, named }) {
  const { person, language, text, said, nth } = across, who = club.whoIs(`p-${person}`);
  return html`<div class="across ${named && "named"} ${less === SCROLLED && "scrolled"}" aria-hidden="true" data-key="across ${nth}">${named && html`<i class="face">${figure(who.colour)}</i>`}
    <p class="line">${named && [html`<b class="whose">${nameOf(who, say)}</b>`, " "]}${text}</p>${less < ALONE && html`<p class="own" lang="${language}">${said}</p>`}${
    less < NO_SIGN && html`<p class="by-ai">${sign(across, say)}</p>`}</div>`;
}

/** For whoever has the screen read out: once, with the speaker's name, when nothing else is being read. It lies over what is seen, for a finger that feels its way, and changes with the line
 * alone: neither what is wrong for a moment nor less room has it said again. The speaker's own words were heard. */
function toldOnce(across, club, say) {
  const { person, text, nth } = across;
  return html`<p data-key="told ${nth}"><span>${nameOf(club.whoIs(`p-${person}`), say)}: ${text} </span><span>${sign(across, say).replace(" ·", ",")}</span></p>`;
}

/** Its place in the wall, there from the beginning of a talk. `shown`: how it is seen now, or null. */
export function putAcross(club, say, shown) {
  const { across } = club.discussion.now;
  return html`<div class="put-across" data-key="put-across">${shown && leaf(across, club, say, shown)}<div class="read-out" role="status" data-key="read-out">${across && toldOnce(across, club, say)}</div></div>`;
}

/** After each drawing: of a line of more than three rows the letters are smaller, and one row is left to the speaker's own words. */
export function measuresTheLine(app) {
  const line = app.querySelector(".across .line");
  if (!line) return;
  const rows = Math.round(line.getBoundingClientRect().height / parseFloat(getComputedStyle(line).lineHeight));
  line.parentNode.classList.toggle("long", rows > ROWS);
}
