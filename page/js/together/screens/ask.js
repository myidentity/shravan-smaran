// A question for this reader alone, aloud: the same steps and the same look as for somebody who reads alone, with a padlock on them. And the phone's
// no to the microphone, whether they wanted to ask or to talk.

import { html } from "../../html.js";
import { draw } from "../../alone/parts.js";
import { answered, listens, thinks } from "../../alone/screens/question.js";
import { andThen, back, button, crown, field, foot, frame, lean, lock, notice } from "../../alone/screens/frame.js";
import { figure } from "../figures.js";
import { asReader } from "../reader.js";
import { top } from "./parts.js";

const PHASES = { listening: listens, thinking: thinks, answer: answered };

export function ask(club, say, app) {
  const { asking } = club;
  if (asking?.phase === "listening" && asking.note === "failed") return notNow(club, say);
  return PHASES[asking?.phase ?? "listening"](asReader(club), say, app);
}

const again = (say, press) => button({ press, sign: "again", word: say("again"), kind: "plain" });

/** Svaram cannot hear now: the microphone is closed, and one press asks anew. */
const notNow = (club, say) => frame({
  crown: crown({ voice: "wide", still: true, row: html`${back(say, "back")}${lock(asReader(club), say)}` }),
  field: field(""),
  wall: html`${lean(figure(club.you.colour), "--part:.5;--wide:min(224px, 26dvh)", "at")}<h1 data-key="spoken">${club.asking.heard}</h1>
    ${notice({ ...asReader(club), notice: "did_not_work" }, say)}${foot(again(say, "ask"), andThen(say))}`,
});

export function noMicrophone(club, say) {
  const asks = club.mic.purpose === "ask";
  const picture = html`${figure(club.you.colour)}<span class="badge">${draw("sign", "micoff")}</span>`;
  return frame({
    kind: asks ? "" : "rosy",
    crown: crown({ voice: "wide", still: true, row: asks ? html`${back(say, "back")}${lock(asReader(club), say)}` : top(club, say, "listen_only") }),
    field: field(draw("view", "low", "bare")),
    wall: html`${lean(picture, "--part:.5;--wide:min(228px, 27dvh)", "at")}<h1 data-key="head">${say("mic_is_off")}</h1>${notice(asReader(club), say)}
      ${asks ? foot(again(say, "mic_again"), andThen(say)) : foot(button({ press: "listen_only", word: say("not_now") }), button({ press: "mic_again", sign: "again", word: say("again"), kind: "main" }))}`,
  });
}
