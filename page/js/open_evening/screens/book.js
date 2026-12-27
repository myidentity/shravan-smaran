// From the count to the last line, on the book's own sheet, and the night's end. There is no call yet: nothing here asks for a microphone.

import { draw } from "../../alone/parts.js";
import { kept } from "../../alone/screens/book.js";
import { along, andThen, back, button, crown, field, foot, frame, notice, together } from "../../alone/screens/frame.js";
import { moment, paper, told, voiceOf } from "../../alone/screens/sheet.js";
import { html } from "../../html.js";
import { nightName } from "../../night.js";
import { figure } from "../../together/figures.js";
import { tilt } from "../../together/people.js";
import { asReader } from "../../together/reader.js";
import { startAClub } from "./first.js";
import { doll, halves, playedBy, THREE, where, windows } from "./parts.js";

export function count(evening, say) {
  const { state } = evening;
  const left = state.count && Math.min(5, Math.max(1, Math.ceil(evening.left(state.count.left_ms) / 1000)));
  const [near, whole] = say.evening("near_the_end", { night: nightName(say) });
  return frame({
    kind: "rosy gather seats counting",
    crown: crown({ row: html`${back(say, "wait")}${where(say)}`, more: html`<div class="promise-box" data-key="head"><h1 role="status">${together(near, 2)}</h1><p>${whole}</p></div>` }),
    field: field(html`${draw("view", "bare")}<p class="begins-in" data-key="begins">${say.evening("begins_in")}</p><p class="counted" role="timer" aria-live="assertive" data-key="counted"><span data-key="${left}">${left}</span></p>`),
    wall: html`<ul class="bench" aria-label="${say("label.who_is_here")}" data-key="bench"><li data-key="you" style="${tilt(0)}" aria-label="${say("you")}">${figure(0, "phones")}<b><span class="its-name">${say("you")}</span></b></li>${
      THREE.map((number) => doll(say, number))}</ul>${playedBy(say)}
      ${notice(asReader(evening), say)}${foot(button({ press: "wait", sign: "stop", word: say("not_now"), kind: "main big" }))}`,
  });
}

export function listening(evening, say) {
  const { held } = evening;
  const press = held
    ? button({ press: "listen", sign: "play", word: say("tap_to_listen"), kind: "main" })
    : button({ press: "pause", sign: "stop", word: say("stop"), kind: "main" });
  return sheet(evening, say, { voice: held ? "stands" : "heard", words: told, press });
}

export const stopped = (evening, say) => sheet(evening, say, { voice: "stands", words: (reader, below) => kept(reader, say, below), press: andThen(say) });

/** That the app plays the three has the place where somebody alone reads the part's name; that the connection is looked for stands above the presses. */
function sheet(evening, say, { voice, words, press }) {
  const reader = asReader(evening);
  return paper({
    row: html`${back(say, "leave")}${voiceOf(voice)}${where(say)}`,
    field: words(reader, `evening ${evening.held} ${reader.notice} ${evening.connection.isDark}`),
    wall: html`${windows(say)}<div class="progress" role="img" aria-label="${say("label.so_far")}" data-key="progress">${along(reader)}</div>
      <p class="meta of-played" data-key="played">${say.evening("played")}</p>${notice(reader, say)}${foot(press)}`,
  });
}

/** The three have gone. Whoever has not come to the end of this milestone herself has heard its end, and no more is said of her. */
export function ended(evening, say) {
  const reader = asReader(evening);
  const { why, finished } = evening.state.evening, night = nightName(say);
  const [over, stays] = why === "top" ? halves(say.evening("that_was")) : finished ? say("the_end", { night }) : say.evening("heard_the_end", { night });
  return paper({
    row: html`${back(say, "leave")}${voiceOf("stands")}${where(say)}`,
    field: html`${field(html`<h1 class="headline" data-key="over">${over}</h1><p class="answer" data-key="here">${stays}</p>`, "asks")}${moment(reader)}`,
    wall: html`${notice(reader, say)}${foot(startAClub(evening, say), button({ press: "cards", sign: "cards", word: say.cards("see"), kind: "main" }))}`,
  });
}
