// The field in which somebody types to Svaram in a talk: a board of its own that hangs from the tree, where Svaram's answer will hang after it. Under it, small, why it stands there.

import { draw } from "../../alone/parts.js";
import { LETTERS } from "../../alone/question.js";
import { levelOf } from "../../alone/fits.js";
import { button, foot, noMic, pair } from "../../alone/screens/frame.js";
import { html } from "../../html.js";
import { voiceBetween } from "../figures.js";

/** As `hanging` in board.js. */
export function toType(club, say) {
  const { writing, number } = club.discussion;
  const key = `types ${number} ${writing.why} ${writing.isOf} ${writing.high} ${club.you.language} ${innerWidth} ${innerHeight} ${document.documentElement.style.getPropertyValue("--seen")}`;
  const isTalk = writing.isOf === "talk" && !club.state.evening; // at the evening nobody else is there who could hear her
  const board = html`<div class="hung whole" data-key="types"><div class="cords still"><i></i>${voiceBetween()}<i></i></div><div class="board" data-key="board">
    <p class="by" data-key="by">${draw("svaram")}<span>${say("ask_svaram")}</span></p>
    <textarea class="ask" rows="1" maxlength="${LETTERS}" enterkeyhint="send" aria-label="${say("your_question")}" placeholder="${say("your_question")}" ${writing.sent && html`readonly`} ${writing.high > 0 && html`style="height:${writing.high}px"`} data-key="question"></textarea>
    ${writing.why && noMic(writing.why, say)}${isTalk && html`<p class="no-mic" data-key="who-hears">${say("only_svaram_reads")}</p>`}</div></div>`;
  return { board, key, level: levelOf(key) };
}

export function typing({ discussion: { writing } }, say) {
  const send = button({ press: "send_svaram", sign: "send", word: say("ask_svaram"), kind: "main", off: Boolean(writing.sent) });
  return foot(writing.why ? pair(button({ press: "mic_again", sign: "again", word: say("again"), kind: "quiet" }), send) : send);
}

const FIELD = ".talk textarea.ask";

/** To be called once: what stands in the field is hers, and no drawing touches it. `press(button)` does what a finger on it would. Gives what is to be called after each drawing. */
export function keepsTheField(app, club, press) {
  const { writing } = club.discussion;
  let field = null, measured = null;

  /** As high as what stands in it, and never higher than the style allows. When that changes everything around it is measured again, which may set its words smaller, and then it would be lower, and then
   * there would be room for them as they were: so for the same words on the same phone it only grows. */
  function grow() {
    field.style.height = "auto";
    const needs = field.scrollHeight + field.offsetHeight - field.clientHeight, of = `${innerWidth} ${field.value}`;
    const high = of === measured ? Math.max(needs, writing.high) : needs;
    measured = of;
    field.style.height = `${high}px`;
    if (high === writing.high) return;
    writing.high = high;
    club.draw();
  }

  app.addEventListener("input", ({ target }) => {
    if (target !== field) return;
    writing.types(target.value);
    grow();
  });
  app.addEventListener("keydown", (event) => {
    if (event.target !== field || event.key !== "Enter" || event.shiftKey || event.isComposing) return;
    event.preventDefault();
    press(app.querySelector('button[data-press="send_svaram"]'));
  });

  return () => {
    const now = app.querySelector(FIELD), isNew = now && now !== field;
    field = now;
    if (isNew) {
      now.value = writing.words;
      now.focus({ preventScroll: true });
    }
    if (now) grow();
  };
}
