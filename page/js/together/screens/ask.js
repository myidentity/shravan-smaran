// A question for this reader alone, aloud: the same steps and the same look as for somebody who reads alone, with a padlock on them. And the phone's
// no to the microphone, whether they wanted to ask or to talk.

import { html } from "../../html.js";
import { draw } from "../../alone/parts.js";
import { answered, listens, thinks } from "../../alone/screens/question.js";
import { andThen, back, button, crown, field, foot, frame, lean, lock, notice } from "../../alone/screens/frame.js";
import { moment, paper, voiceOf } from "../../alone/screens/sheet.js";
import { figure } from "../figures.js";
import { asReader } from "../reader.js";
import { top } from "./parts.js";

const PHASES = { listening: listens, thinking: thinks, answer: answered };
const LONG = 60; // letters of a question: more than this is set smaller

export function ask(club, say, app) {
  const { asking } = club;
  if (asking?.phase === "listening" && asking.note === "failed") return notNow(club, say);
  return PHASES[asking?.phase ?? "listening"](asReader(club), say, app);
}

const again = (say, press) => button({ press, sign: "again", word: say("again"), kind: "plain" });

/** Nothing can be heard of a question now, and one press asks anew: on the book's sheet, `inside` over the picture of the reader's own line. */
const cannotAsk = (reader, say, inside, press) => paper({
  row: html`${back(say, "back")}${voiceOf("stands")}<span class="right" data-key="right">${lock(reader, say)}</span>`,
  field: html`<section class="field asks" data-key="field">${inside}</section>${moment(reader)}`,
  wall: html`${notice(reader, say)}${foot(again(say, press), andThen(say))}`,
});

/** Svaram cannot hear now: the microphone is closed, and their words stay. */
function notNow(club, say) {
  const { heard } = club.asking;
  const words = html`<h1 class="spoken ${heard.length > LONG && "long"}" data-key="spoken">${heard}</h1>`;
  return cannotAsk({ ...asReader(club), notice: "did_not_work" }, say, words, "ask");
}

/** Where nobody is there who reads what one types: a question for this reader alone, and the room without a talk. In a talk the field stands there instead (`../talk/field.js`). */
export function noMicrophone(club, say) {
  const [no, more] = say(`no_mic.${club.mic.why}`);
  if (club.mic.purpose === "ask") {
    const words = html`<span class="of-no" data-key="no">${draw("sign", "micoff")}</span><h1 class="headline" data-key="head">${no}</h1>${more && html`<p class="no-mic" data-key="no-mic">${more}</p>`}`;
    return cannotAsk(asReader(club), say, words, "mic_again");
  }
  const picture = html`${figure(club.you.colour)}<span class="badge">${draw("sign", "micoff")}</span>`;
  return frame({
    kind: "rosy",
    crown: crown({ voice: "wide", still: true, row: top(club, say, "listen_only") }),
    field: field(draw("view", "low", "bare")),
    wall: html`${lean(picture, "--part:.5;--wide:min(228px, 27dvh)", "at")}<h1 data-key="head">${no}</h1>${more && html`<p class="no-mic" data-key="no-mic">${more}</p>`}${notice(asReader(club), say)}
      ${foot(button({ press: "listen_only", word: say("not_now") }), button({ press: "mic_again", sign: "again", word: say("again"), kind: "main" }))}`,
  });
}
