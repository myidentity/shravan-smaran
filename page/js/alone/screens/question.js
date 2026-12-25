// A question, aloud or in writing: she asks, the book thinks, the answer; and what stands there when it cannot be asked.
// Aloud also for somebody of a club, who has a figure of their own and cannot type (`../../together/reader.js`).

import { mayAskAgain, stillNoAnswer } from "../../asking.js";
import { html } from "../../html.js";
import { draw } from "../parts.js";
import { LETTERS } from "../question.js";
import { andThen, back, book, button, crown, field, foot, frame, lean, lock, notice, pair } from "./frame.js";
import { readFar } from "./text.js";

const LONG = 60; // letters of a question: more than this is set smaller
const LONG_ANSWER = 170;
const SLOW = 3000; // milliseconds: a question that is not taken by then has no connection
const long = (text, most = LONG) => text.length > most && "long";

/** Out of the question on the left; on the right her microphone while it is open, and in a club the lock. */
const row = (reader, say) => html`${back(say, "back")}<span class="right" data-key="right">${
  reader.talk.mic.state === "open" && reader.question?.phase !== "listening" &&
  html`<button type="button" class="mic" data-press="mic_off" aria-label="${say("label.turn_mic_off")}">${draw("sign", "mic")}</button>`}${lock(reader, say)}</span>`;
/** Whoever asks: the reader, or in a club their own figure. */
const asker = (reader, ...how) => (reader.figure ? reader.figure(...how) : draw("reader", ...how));
const by = (sign, words) => html`<p class="by" role="status" data-key="by">${words && html`${sign}<span>${words}</span>`}</p>`;
const tree = () => draw("svaram");
const mic = () => html`<span class="lit">${draw("sign", "mic")}</span>`;
const type = (say, kind, word, sign = "pen") => button({ press: "type", sign, word: say(word), kind });

/** She speaks. */
export function listens(reader, say) {
  const { question, talk } = reader;
  const { phoneAsks, state } = talk.mic;
  const words = phoneAsks ? say("press_allow") : state !== "open" ? null : question.note === "nothing" ? say("not_heard_you") : say("hears_you");
  return frame({
    crown: crown({ voice: "wide", still: true, row: row(reader, say) }),
    field: field(""),
    wall: html`<div class="heard" style="--wide:min(246px, 29dvh)" data-key="lean">${state === "open" && html`<span class="rings"><i></i><i></i></span>`}${
      asker(reader, "speaks")}</div>${by(mic(), words)}<h1 class="spoken follows ${long(question.heard)}" data-key="spoken">${question.heard}</h1>
      ${notice(reader, say)}${foot(!reader.inClub && type(say, "quiet", "type_instead"), button({ press: "done", sign: "done", word: say("done"), kind: "main", off: state !== "open" }))}`,
  });
}

/** She types. The question stays in the field until the server has taken it. */
export function typing(reader, say) {
  const { question, over } = reader;
  const sends = question.phase === "sending";
  const more = sends && Date.now() - question.since > SLOW ? "searching" : question.note;
  return frame({
    kind: "typed",
    crown: crown({ voice: "wide", still: true, row: row(reader, say) }),
    field: field(""),
    wall: html`${lean(draw("reader"), "--part:.5;--wide:128px", "at")}${notice(reader, say, { more: more ?? (over === "talk" ? "over_talk" : null) })}
      <div class="typing" data-key="typing"><textarea class="ask" rows="1" maxlength="${LETTERS}" enterkeyhint="send" aria-label="${say("your_question")}" placeholder="${
        say("your_question")}" ${sends && html`readonly`}></textarea>${
        !over && !sends && html`<button type="button" class="mic" data-press="speak" aria-label="${say("label.speak")}">${draw("sign", "mic")}</button>`}</div>
      ${foot(readFar(reader, say, "quiet"), button({ press: "send", sign: "send", word: say("send"), kind: "main", off: sends }))}`,
  });
}

/** The book looks for the answer. */
export function thinks(reader, say) {
  const { question } = reader;
  const now = Date.now();
  const more = question.note === "failed" ? "did_not_work" : stillNoAnswer(question, now) ? "no_answer_yet" : null;
  return frame({
    crown: crown({ voice: "thinking", row: row(reader, say) }),
    field: field(""),
    wall: html`${lean(asker(reader, "up"), "--part:.5;--wide:min(224px, 26dvh)", "at")}<h1 class="${long(question.question)}" data-key="spoken">${question.question}</h1>
      ${by(tree(), say("thinking"))}${notice(reader, say, { more })}
      ${foot(mayAskAgain(question, now) && button({ press: "retry", sign: "again", word: say("again") }), andThen(say, "plain at-main"))}`,
  });
}

const writtenAnswer = ({ question }, say) => (question.kind === "line"
  ? html`<p class="by" data-key="by">${tree()}<span>${say("from_the_book")}</span></p>`
  : html`<p class="answer ${long(question.answer, LONG_ANSWER)}" aria-live="polite" data-key="answer">${question.answer}</p>`);

/** The book's own line under an answer, on a leaf with its cover. */
const rests = ({ question }, say) => question.book && html`<blockquote class="book rests" aria-label="${say("from_the_book")}" data-key="rests">${
  draw("cover")}<div class="leaf"><p>${question.book}</p></div></blockquote>`;

/** The question and what the book says to it. Whatever is too long for the phone is scrolled here, and the presses stay. */
export const told = (reader, say, asked, more = null) => html`<div class="told" tabindex="0" data-key="told"><p class="quoted" data-key="asked">${asked}</p>${more}${
  writtenAnswer(reader, say)}${rests(reader, say)}</div>`;

/** What can be done under an answer in writing. */
export function under(reader, say) {
  const { sound, kind } = reader.question;
  const more = type(say, "plain", "ask_more");
  const hear = sound && kind !== "line" && button({ press: "hear_it", sign: "ear", word: say("hear_it") });
  return [hear ? pair(hear, more) : more, andThen(say)];
}

/** By ear: an answer that Svaram says aloud, or one in writing. */
export function answered(reader, say, app) {
  const { question } = reader;
  const aloud = question.how === "aloud";
  const held = question.kind === "held";
  const stands = held ? null : book(say, app, "--wide:min(140px, 17dvh);right:38px");
  const presses = aloud ? [button({ press: "speak", sign: "mic", word: say("ask_more") }), andThen(say)] : under(reader, say);
  return frame({
    kind: held ? "rosy" : "",
    crown: crown({ voice: held ? "open" : "side", still: !question.speaking, row: row(reader, say) }),
    field: field(held && draw("view", "boy")),
    wall: html`${lean(asker(reader), `left:${held ? 24 : 26}px;--wide:min(${held ? "158px, 19dvh" : "172px, 18dvh"});--tilt:7deg`)}${stands}
      ${told(reader, say, `“${question.question}”`, question.kind !== "line" && by(tree(), say("answers")))}${notice(reader, say)}${foot(...presses)}`,
  });
}

const writes = (more = null) => lean(html`${draw("reader", "writes")}${more}`, "--part:.5;--wide:min(228px, 27dvh)", "at");

export const noMicrophone = (reader, say) => frame({
  crown: crown({ voice: "wide", still: true, row: row(reader, say) }),
  field: field(draw("view", "low", "bare")),
  wall: html`${writes(html`<span class="badge">${draw("sign", "micoff")}</span>`)}<h1 data-key="head">${say("mic_is_off")}</h1>${notice(reader, say)}
    ${foot(andThen(say, "plain"), type(say, "main", "type_question"))}`,
});

/** It cannot be asked, or not aloud: a headline, and what she can do. */
export function over(reader, say) {
  const { words } = reader.question;
  const [head, more] = [say(words)].flat();
  const mayType = words !== "over_all";
  return frame({
    kind: "rosy",
    crown: crown({ voice: "wide", still: true, row: row(reader, say) }),
    field: field(draw("view", "low", "bare")),
    wall: html`${mayType ? writes() : lean(draw("holding"), "--part:.5;--wide:min(228px, 27dvh)", "at")}<div role="status" data-key="head"><h1>${head}</h1><p class="answer">${more}</p></div>
      ${notice(reader, say)}${mayType ? foot(andThen(say, "plain"), type(say, "main", "type_question")) : foot(andThen(say))}`,
  });
}

