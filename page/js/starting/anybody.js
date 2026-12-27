// A club that anybody may find, as it is started: the one choice at "Who comes along?", and what stands there in the place of the names. `model.js` holds what has been chosen.

import { draw } from "../alone/parts.js";
import { html } from "../html.js";
import { speaker } from "../words.js";
import { free } from "./drawings.js";

/** Its words, in the language of the page. */
export const ofAnOpenClub = ({ language }) => (key, values) => speaker(language())(`open_club.${key}`, values);

/** One sentence, and whether it is so. Off, it says that a club that was started by invitation stays one; on, what she who starts it can do later, in the words of the presses that do it (`../together/screens/`,
 * `its_door.js` and `aside.js`). */
export const choice = ({ anybody }, own) => html`<button type="button" class="finds" role="switch" aria-checked="${String(anybody)}" data-press="anybody_finds" data-key="finds"><span class="word-on"><b>${
  own("anybody")}</b><small>${own(anybody ? "anybody_on" : "anybody_off")}</small></span><i class="switch">${draw("sign", "done")}</i></button>${anybody && html`<p class="later" data-key="later">${own("later")}</p>`}`;

/** What the server says of her words, or that it cannot say anything now: the sentence for each. */
export const OF_THE_GUARD = { cannot_stand: (own) => own("cannot_stand"), one_moment: (own) => own("one_moment"), all_today: (_, say) => say.letters("all_today") };

/** What the club is for, in the place of the friends' names, and what is said of it. The words in the field are hers: `presses.js` puts them there. */
export const whatFor = ({ wrong, notice }, own, say) => html`<div class="what-for ${wrong === "about" && "is-wrong"}" data-key="what-for"><label for="what-for">${own("what_for")}</label><textarea id="what-for" rows="1" maxlength="80" enterkeyhint="done" placeholder="${
  own("may_be_empty")}" ${wrong === "about" && html`aria-invalid="true"`}></textarea></div>${notice in OF_THE_GUARD && html`<p class="notice" role="status" data-key="guard">${OF_THE_GUARD[notice](own, say)}</p>`}`;

/** Nobody waits by name: three places are kept free. */
export const anybodys = () => html`<ul class="bench names nobody for-anybody" aria-hidden="true" data-key="friends">${[0, 1, 2].map(() => html`<li>${free()}</li>`)}</ul>`;
