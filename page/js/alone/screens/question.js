// A question, aloud or in writing: she asks, the book thinks, the answer; and what stands there when it cannot be asked. All of it on the book's own
// sheet: her words, and then the answer, stand where the sentence stood, and the picture of her line stays under them.
// Aloud also for somebody of a club, who has a padlock and cannot type (`../../together/reader.js`).

import { mayAskAgain, stillNoAnswer } from "../../asking.js";
import { html } from "../../html.js";
import { small } from "../../shelf/covers.js";
import { besideIt, isNotYet, leadsOn } from "../not_yet.js";
import { draw } from "../parts.js";
import { LETTERS, isTypedOnly } from "../question.js";
import { back, button, field, foot, lock, noMic, notice, outOfIt } from "./frame.js";
import { moment, paper, voiceOf } from "./sheet.js";
import { besideReadFar } from "./text.js";

const LONG = 60; // letters of a question: more than this is set smaller
const LONG_ANSWER = 170;
const SLOW = 3000; // milliseconds: a question that is not taken by then has no connection
const long = (text, most = LONG) => text.length > most && "long";

/** `inside` stands where the sentence stood. At the top the way out of the question on the left, and `voice` where nothing under it says how the voice is;
 * on the right, in a club, her microphone while it is open under an answer, and the lock. */
function sheet(reader, say, { voice = null, inside, wall }) {
  const isOpen = reader.inClub && reader.talk.mic.state === "open" && reader.question?.phase !== "listening";
  const mic = isOpen && html`<button type="button" class="mic" data-press="mic_off" aria-label="${say("label.turn_mic_off")}">${draw("sign", "mic")}</button>`;
  return paper({
    row: html`${back(say, "back")}${voice && voiceOf(voice)}<span class="right" data-key="right">${mic}${lock(reader, say)}</span>`,
    field: html`${field(inside, "asks")}${moment(reader)}`,
    wall,
  });
}

/** How it stands with the voice, by a sign and in words, with what can be done about it. */
const by = (sign, words, more = null) => html`<p class="by" role="status" data-key="by">${words && html`${sign}<span>${words}</span>${more}`}</p>`;
const spoken = (words, kind = "") => html`<h1 class="spoken ${kind} ${long(words)}" data-key="spoken">${words}</h1>`;
const type = (say, kind, word) => button({ press: "type", sign: "pen", word: say(word), kind });

/** The press that is held while she speaks (`../../hold.js`), the lowest of all and as wide as the panel: it stays where it is under her finger, whatever changes above it. */
const hold = ({ talk }, say) => html`<button type="button" class="main holds ${talk.isHeld && "is-held"}" data-press="hold" data-hold aria-label="${say("hold.label")}" aria-pressed="${String(Boolean(talk.isHeld))}">${
  html`<span class="lit">${draw("sign", "mic")}</span>`}<span class="word-on">${say(talk.isHeld ? "hold.let_go" : "hold.word")}</span></button>`;

/** She speaks, or is about to. The large microphone is a picture and no press. Until the phone has opened hers nobody hears her: it is unlit, and nothing says that anybody does. Once it is open it is lit, and what she is to do stands
 * under it, until her own words, or that none were heard, come in that place. */
export function listens(reader, say) {
  const { question, talk } = reader;
  if (!reader.inClub) return holds(reader, say);
  const { phoneAsks, state } = talk.mic;
  const isOpen = state === "open";
  const head = isOpen && !question.heard && say(question.note === "nothing" ? "not_heard_you" : "speak_question");
  const small = isOpen ? say("hears_you") : phoneAsks && say("press_allow");
  const ready = button({ press: "done", sign: "done", word: say("done"), kind: "main", off: !isOpen });
  return sheet(reader, say, {
    inside: html`<div class="speaks" data-key="speaks"><span class="large-mic ${isOpen && "open-now"}">${draw("sign", "mic")}</span>${question.heard && spoken(question.heard, "follows")}
      <div class="says" role="status" data-key="says">${head && html`<h1 class="headline">${head}</h1>`}${small && html`<p>${small}</p>`}</div></div>`,
    wall: html`${notice(reader, say)}${foot(!reader.inClub && type(say, "quiet", "type_instead"), besideReadFar(reader, say, ready, "quiet"))}`,
  });
}

/** Whoever reads alone holds a press while she speaks. Before it, and between two holds, the microphone is unlit, and what stands under it says what she is to do. */
function holds(reader, say) {
  const { question, talk } = reader, { phoneAsks, state } = talk.mic;
  const isOpen = talk.isHeld && state === "open";
  const head = isOpen ? !question.heard && say("speak_question") : !phoneAsks && say({ keep: "hold.keep", nothing: "hold.not_heard" }[question.note] ?? "hold.head");
  const small = isOpen ? say("hold.hears_you") : phoneAsks && say("press_allow");
  return sheet(reader, say, {
    inside: html`<div class="speaks" data-key="speaks"><span class="large-mic ${isOpen && "open-now"}">${draw("sign", "mic")}</span>${question.heard && spoken(question.heard, "follows")}
      <div class="says" role="status" data-key="says">${head && html`<h1 class="headline">${head}</h1>`}${small && html`<p>${small}</p>`}</div></div>`,
    wall: html`${notice(reader, say)}${foot(besideReadFar(reader, say, type(say, "quiet", "type_instead"), "quiet"), hold(reader, say))}`,
  });
}

/** She types, on the paper itself. The question stays there until the server has taken it. Beside the press that sends it stands the way to speaking; where the phone has given no microphone that is said small under her
 * words, and in that place it can be asked for once more. In a book that is asked in writing only nothing stands in that place, and nothing is said of speaking. */
export function typing(reader, say) {
  const { question } = reader;
  const speaks = !isTypedOnly(reader), over = speaks && reader.over;
  const sends = question.phase === "sending";
  const more = sends && Date.now() - question.since > SLOW ? "searching" : question.note;
  const send = button({ press: "send", sign: "send", word: say("send"), kind: "main", off: sends });
  const aloud = speaks && !over && !sends && (question.noMic ? button({ press: "speak", sign: "again", word: say("again"), kind: "quiet once-more" })
    : button({ press: "speak", sign: "mic", word: say("speak_instead"), lit: true }));
  return sheet(reader, say, {
    voice: "stands",
    inside: html`<div class="typing" data-key="typing"><textarea class="ask" rows="1" maxlength="${LETTERS}" enterkeyhint="send" aria-label="${say("your_question")}" placeholder="${
      say("your_question")}" ${sends && html`readonly`}></textarea>${question.noMic && noMic(question.noMic, say)}</div>`,
    wall: html`${notice(reader, say, { more: more ?? (over === "talk" ? "over_talk" : null) })}
      ${foot(aloud, besideReadFar(reader, say, send, "quiet"))}`,
  });
}

/** The book looks for the answer. */
export function thinks(reader, say) {
  const { question } = reader;
  const now = Date.now();
  const more = question.note === "failed" ? "did_not_work" : stillNoAnswer(question, now) ? "no_answer_yet" : null;
  return sheet(reader, say, {
    inside: html`${spoken(question.question)}${by(voiceOf("thinks"), say("thinking"))}`,
    wall: html`${notice(reader, say, { more })}
      ${foot(mayAskAgain(question, now) && button({ press: "retry", sign: "again", word: say("again") }), outOfIt(reader, say, "plain at-main"))}`,
  });
}

const writtenAnswer = ({ kind, answer }) =>
  kind !== "line" && html`<p class="answer ${long(answer, LONG_ANSWER)}" aria-live="polite" data-key="answer">${answer}</p>`;

/** The book's own line under an answer, on a leaf with its cover. */
const rests = ({ book }, say) => book && html`<blockquote class="book rests" aria-label="${say("from_the_book")}" data-key="rests">${
  small(say.of)}<div class="leaf"><p>${book}</p></div></blockquote>`;

/** The question and what the book says to it. Whatever is too long for the phone is scrolled here (`runsOn`); the question, whether the answer is heard now,
 * and the presses stay. */
export function told(reader, say) {
  const { question } = reader;
  const { sound, kind } = question;
  const isHeard = question.speaking || reader.said?.isHeard;
  const hear = sound && kind !== "line" && button({ press: "hear_it", sign: "ear", word: say("hear_it") });
  return html`<p class="quoted" data-key="asked">“${question.question}”</p>${by(voiceOf(isHeard ? "heard" : "stands"), say(kind === "line" ? "from_the_book" : "answers"), hear)}
    <div class="told" tabindex="0" data-key="told">${writtenAnswer(question)}${isNotYet(reader) && besideIt(reader, say)}${rests(question, say)}</div>`;
}

/** After each drawing: an answer that is too long for its place fades out at its foot, so that one sees there is more. */
export function runsOn(app) {
  for (const one of app.querySelectorAll(".told")) one.classList.toggle("runs-on", one.scrollHeight > one.clientHeight + 1);
}

/** Out of an answer; under "We haven't come to that yet", which asks whether to read on, the press says yes to it. */
const onFrom = (reader, say, kind = "main") => (isNotYet(reader) ? leadsOn(reader, say, kind) : outOfIt(reader, say, kind));
/** "Ask something else", in the way in which she has asked: aloud, or in the field. */
const askMore = ({ question }, say) => (question.how === "aloud" ? button({ press: "speak", sign: "mic", word: say("ask_more") }) : type(say, "plain", "ask_more"));

/** What can be done under an answer. */
export const under = (reader, say) => [askMore(reader, say), onFrom(reader, say)];

/** By ear: an answer that Svaram says aloud, or one in writing. Whoever has asked aloud holds the same press for the next question, in the same place. */
export function answered(reader, say) {
  const presses = reader.question.how === "aloud" && !reader.inClub && !reader.over ? [onFrom(reader, say, "plain"), hold(reader, say)] : under(reader, say);
  return sheet(reader, say, { inside: told(reader, say), wall: html`${notice(reader, say)}${foot(...presses)}` });
}

/** It cannot be asked, or not aloud: a headline, and what she can do. */
export function over(reader, say) {
  const { words } = reader.question;
  const [head, more] = [say(words)].flat();
  const mayType = words !== "over_all";
  return sheet(reader, say, {
    voice: "stands",
    inside: html`<div role="status" data-key="head"><h1 class="headline">${head}</h1><p class="answer">${more}</p></div>`,
    wall: html`${notice(reader, say)}${mayType ? foot(outOfIt(reader, say, "plain"), type(say, "main", "type_question")) : foot(outOfIt(reader, say))}`,
  });
}
