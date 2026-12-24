// A question to Svaram: she speaks, Svaram thinks, Svaram answers.

import { mayAskAgain, stillNoAnswer } from "../asking.js";
import { html } from "../html.js";
import { sign, wave } from "../signs.js";
import { band } from "./band.js";
import { button, face } from "./parts.js";
import { askButton, book, pair } from "./reading.js";

const LEFT = [18, 40, 26, 54];
const RIGHT = [54, 30, 44, 20];
const VOICE = [8, 16, 22, 13, 5];
const LONG = 44; // letters: more than this is set smaller

const stopped = (club) => html`<div class="stopped" data-key="stopped"><div class="band"><p class="book-text" aria-current="true">
  ${club.night && band(club).text}</p></div></div>`;

const micButton = (club, say) => (club.mic.state === "off"
  ? askButton(club, say)
  : button(club, { press: "mic_off", icon: "mic_off", size: 34, label: say("label.turn_mic_off") }));

const andThen = (club, say) => button(club, { press: "go_on", icon: "play", word: say("and_then"), kind: "go" });

export function speaks(club, say) {
  const { note, heard } = club.asking;
  const on = club.mic.state === "open";
  const words = heard || (note === "nothing" && say("not_heard_you")) || (note === "failed" && say("did_not_work"));
  const middle = html`${stopped(club)}<div class="panel" data-key="panel" role="status" ${on && html`aria-label="${say("label.svaram_hears")}"`}>
    <div class="ear ${on && "on"}">${wave(LEFT)}<span class="mouth">${sign(note === "failed" ? "mic_off" : "mic", 60)}</span>${wave(RIGHT)}</div>
    ${said(words)}</div>`;
  if (note === "failed") return book(club, say, middle, [pair(null, micButton(club, say)), andThen(club, say)], "asks");
  return book(club, say, middle, [
    pair(button(club, { press: "say_line_closing", icon: "again", word: say("again") }), micButton(club, say)),
    button(club, { press: "done", icon: "tick", word: say("done"), kind: "go" }),
  ], "asks");
}

const said = (words) => html`<p class="said ${words && words.length > LONG && "long"}" data-key="said">${words}</p>`;

export function thinks(club, say) {
  const now = Date.now();
  const { note, question } = club.asking;
  const word = note === "failed" ? say("did_not_work") : stillNoAnswer(club.asking, now) && say("no_answer_yet");
  const again = mayAskAgain(club.asking, now) && button(club, { press: "retry", icon: "again", word: say("again") });
  const middle = html`${stopped(club)}<div class="panel thinks" data-key="panel">
    <div class="dots ${note !== "failed" && "on"}" role="img" aria-label="${say("label.thinking")}"><i></i><i></i><i></i></div>
    <div class="own">${herself(club, say)}${said(question)}</div><p class="note" role="status">${word}</p></div>`;
  return book(club, say, middle, [pair(again || null, micButton(club, say)), andThen(club, say)], "asks");
}

/** Her circle beside her question, with the badge that says whether her microphone is on. */
function herself(club, say) {
  const on = club.mic.state === "open";
  const badge = html`<span class="badge ${on && "on"}">${sign(on ? "mic" : "mic_off", 15, 2.8)}</span>`;
  return html`<span class="round" role="img" aria-label="${say(on ? "label.svaram_hears" : "label.your_mic_off")}">
    ${face(club.you, say, 40, badge)}</span>`;
}

export function answers(club, say) {
  const { question, answer, speaking } = club.asking;
  const middle = html`${stopped(club)}<div class="answer" data-key="answer">
    <div class="asked">${herself(club, say)}<p>${question}</p></div>
    <div class="panel tells"><span role="img" aria-label="${say("label.only_you")}">${wave(VOICE, speaking ? "moves" : "")}</span>
      <div class="words" tabindex="0"><p aria-live="polite">${answer}</p></div></div></div>`;
  return book(club, say, middle, [
    pair(button(club, { press: "say_answer", icon: "again", word: say("again") }), micButton(club, say)),
    andThen(club, say),
  ], "asks");
}
