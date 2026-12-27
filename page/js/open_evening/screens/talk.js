// The talk of an open evening. The three have their turns, their words on paper that stands beside them, for only Svaram's words hang from the tree; then it is hers. Nobody
// here pretends to listen: while she speaks the three rest, and one sentence says who hears her.

import { draw } from "../../alone/parts.js";
import { button, crown, frame, seeking } from "../../alone/screens/frame.js";
import { html } from "../../html.js";
import { field, hanging } from "../../together/talk/board.js";
import { toType, typing } from "../../together/talk/field.js";
import { leaning, seats } from "../../together/talk/people.js";
import { presses, wayOut, whoIsSvaram } from "../../together/talk/screens.js";
import { doll, halves, playedBy, THREE, to, where } from "./parts.js";

export function talk(evening, say) {
  const { discussion, turns, mic, call } = evening;
  const isTyping = discussion.writing.isOpen;
  const hung = isTyping ? toType(evening, say) : hanging(evening, say, (words) => to(evening, say, words));
  const said = hung ? null : turns.last;
  const speaks = !hung && turns.now?.began ? turns.now.who : null;
  const isOpen = mic.state === "open";
  const nowYou = evening.isHers && !hung && !isOpen;
  const rests = speaks === null && !hung && (isOpen || evening.isHers);
  const [now, how] = halves(say.evening("now_you"));
  const [mine] = seats(evening, say);
  return frame({
    kind: `rosy talk seats evening-talk ${isTyping ? "types" : ""} ${hung ? `gives-${hung.level}` : ""}`,
    crown: crown({
      voice: hung || said ? null : "open", still: !call.svaram.speaking, row: html`${wayOut(evening, say)}${where(say)}`,
      more: nowYou && html`<div class="promise-box" data-key="head"><h1 role="status">${now}</h1><p>${how}</p></div>`,
    }),
    field: field(hung, said && onPaper(said)),
    wall: html`<ul class="bench" aria-label="${say("label.who_is_here")}" data-key="bench">${leaning(mine, say, { looksUp: hung !== null })}${
      THREE.map((number) => doll(say, number, { speaks: number === speaks, rests, up: hung !== null }))}</ul>${playedBy(say)}
      ${tells(evening, say, isOpen && !discussion.asks)}${isTyping ? typing(evening, say) : presses(evening, say, button({ press: "end_evening", word: say.evening("end"), kind: "main" }))}`,
  });
}

/** `--seat-of`: over whom the corner of the paper points. It is read out only where the turn is not heard. */
const onPaper = ({ number, who, text, alone }) => html`<p class="says-it" style="--seat-of:${who}" aria-live="${alone ? "polite" : "off"}" data-key="turn ${number}">${text}</p>`;

/** What is wrong now, or what the phone waits for; else, while her microphone is open, who hears her. */
function tells(evening, say, isHeard) {
  const { mic, trouble, wasLong, connection, discussion } = evening;
  if (!trouble && (connection.isDark || discussion.isCut)) return html`<p class="notice" data-key="notice">${seeking(say)}</p>`;
  const key = trouble ? "did_not_work" : mic.phoneAsks ? "press_allow" : wasLong ? "was_long" : discussion.now.note;
  if (key || !isHeard) return html`<p class="notice" role="status" data-key="notice">${key && say(key)}</p>${!key && !discussion.writing.isOpen && whoIsSvaram(evening, say)}`;
  const [three, svaram] = halves(say.evening("cannot_hear"));
  return html`<p class="knows hears-whom" role="status" data-key="notice">${draw("svaram")}<span>${three} <b>${svaram}</b></span></p>`;
}
