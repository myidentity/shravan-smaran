// The room of a club that reads apart. Nobody starts the book there: each reads at home, and here they only talk. One alone is told that they are the first, and is in no
// call; the talk opens by itself when somebody comes, and after it has ended by a press.

import { draw, svg } from "../../alone/parts.js";
import { button, crown, field, foot, frame, pair } from "../../alone/screens/frame.js";
import { html } from "../../html.js";
import { figure } from "../figures.js";
import { nameOf, tilt } from "../people.js";
import { askSvaram, doneAsking, hearThem, microphone, talk } from "../talk/screens.js";
import { readOn } from "./club_page.js";
import { enough, top, wrongNow } from "./parts.js";

const KEPT = 3; // places beside this reader's on the wall

/** Somebody who may still come: a place kept free on the wall. */
const free = html([svg("0 0 120 138", '<path class="kept-free" d="M14 138v-8c-1-26 16-36 36-40-8-7-12-20-12-37 0-22 9-34 23-34s23 12 23 34c0 17-4 30-12 37 20 4 37 14 36 40v8"/>', "person")]);

/** What the part left of the story leads to: nothing, once it is finished. */
const onward = (club, say, kind) => club.page?.mine !== "finished" && readOn(say, kind);

/** Whoever has seen somebody here is not the first, and their talk does not begin once more by itself. */
function headline(club, say) {
  const { over } = club.state;
  if (over) return [say(`over.${over}`)];
  return club.seen.size > 0 ? [say("nobody_now")] : [say("some_here")[0], say("talk_begins")];
}

export function alone(club, say) {
  const [first, more] = headline(club, say);
  const kept = (club.page?.people ?? []).slice(0, KEPT);
  return frame({
    kind: "rosy seats only-talk",
    crown: crown({ still: true, row: top(club, say), more: html`<div class="promise-box" data-key="head"><h1>${first}</h1>${more && html`<p>${more}</p>`}</div>` }),
    field: field(draw("view")),
    wall: html`<ul class="bench" data-key="bench"><li data-key="${club.you.id}" style="${tilt(0)}">${figure(club.you.colour)}<b><span class="its-name">${say("you")}</span></b></li>${kept.map((one) =>
      html`<li class="not-here" aria-hidden="true" data-key="${one.id}">${free}<b><span class="its-name">${nameOf(one, say)}</span></b></li>`)}</ul>
      ${wrongNow(club, say)}${foot(onward(club, say, "main"))}`,
  });
}

/** Several are here and no talk is open: it has ended, or none of them has begun the book. */
export function presses(club, say) {
  const { enough: isEnough, may_discuss: may } = club.state;
  const begin = may && button({ press: "discuss", sign: "people", word: say("talk"), kind: "main" });
  const mic = !isEnough && (!begin || club.mic.state !== "off") && microphone(club, say);
  const on = onward(club, say, begin ? "plain" : "main");
  return html`${isEnough && enough(say)}${begin ? foot(mic && on ? pair(mic, on) : mic || on, begin) : foot(mic, on)}`;
}

// ---- the talk

/** Not while this reader asks: then Svaram listens. */
const lost = (club, say) => !club.state.svaram_spent && !club.discussion.asks && html`<p class="lost" data-key="lost">${say("lost")}</p>`;

function ofTheTalk(club, say) {
  const done = doneAsking(club, say);
  if (done) return foot(done);
  const mic = microphone(club, say), ask = askSvaram(club, say, club.call.voices.woken ? "main" : "plain");
  if (!club.call.voices.woken) return foot(ask ? pair(mic, ask) : mic, hearThem(say));
  return ask ? html`<nav class="talking" data-key="foot">${mic}${ask}</nav>` : foot(microphone(club, say, "main"));
}

export const talkOnly = (club, say, app) => talk(club, say, app, { more: "only-talk", quietly: lost, below: ofTheTalk });
