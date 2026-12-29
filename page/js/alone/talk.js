// A question aloud: her microphone, the call with Svaram, and what comes back. By ear Svaram answers aloud and may be asked on;
// by eye one press is one question, the microphone closes as soon as it is complete, and the answer is read.

import { Call } from "../call.js";
import { Microphone } from "../mic.js";
import { Rest } from "../rest.js";
import { NO, aloud, field, heard, isTypedOnly, no } from "./question.js";

export class Talk {
  constructor(reader) {
    this.reader = reader;
    this.rest = new Rest();
    this.mic = new Microphone(() => this.micChanged());
    this.call = new Call({
      pass: (room) => this.pass(room),
      changed: () => reader.draw(),
      told: (message) => this.told(message),
      lost: () => this.lost(),
      unheard: () => this.unheard(),
    });
  }

  get question() {
    return this.reader.question?.how === "aloud" ? this.reader.question : null;
  }

  /** In the tap itself: the book falls silent, then the microphone is asked for. */
  async start() {
    const { reader } = this;
    const { line, place: before, question: was } = reader;
    this.typed = was?.how === "typed" && was.phase === "field" ? was.text : ""; // they stand in the field again if the phone gives no microphone
    this.from = before;
    this.hush();
    this.shut();
    reader.book.stop();
    reader.said.stop();
    this.call.voices.wake();
    this.call.prepare();
    this.rest.stir();
    this.mic.open("ask");
    Object.assign(reader, { place: "asking", question: aloud() });
    const { turn } = reader.question;
    const why = await reader.tell("ask", before === "reading" ? { line } : {});
    if (this.question?.turn === turn && (why || reader.you?.place !== "asking")) this.refused(why, before);
  }

  refused(why, before) {
    const { reader } = this;
    const words = NO[why];
    this.shut();
    this.back();
    if (why === "all" && before === "reading") {
      Object.assign(reader, { place: "reading", question: null, notice: words }); // the book never stops for it
      return reader.follow();
    }
    reader.question = this.instead(words);
    if (!reader.question) reader.complain();
    reader.follow();
    reader.bring();
  }

  /** What stands there when she cannot be heard, for `words`, or for a reason that nobody knows. By eye it is always the field, with what she had typed; by ear it is said, and the field is a press away. Where the book is asked in
   * writing only, and the press was quicker than the server's word of it, it is the field alone. */
  instead(words) {
    if (isTypedOnly(this.reader) && words !== NO.all) return field(this.typed);
    if (this.reader.way === "eye" && words !== NO.all) return field(this.typed, words ?? "did_not_work");
    return words ? no(words) : null;
  }

  /** From the question to where it was asked from, without a word to the server. */
  back() {
    this.reader.place = this.reader.way === "eye" ? "text" : this.from === "ended" ? "ended" : "paused";
  }

  async pass(room) {
    const { answer, why } = await this.reader.server.ask("pass", { room });
    if (["talk", "calls", "all"].includes(why)) this.ended(NO[why]);
    return answer;
  }

  /** Brings microphone and call to where she is. */
  follow() {
    const { reader, mic, call, question } = this;
    const asks = reader.place === "asking";
    if (question && question.ask === null && reader.waiting === 0 && reader.you?.ask) this.number(reader.you.ask);
    if (!asks && mic.state !== "off") this.shut();
    if (mic.state === "open") call.speech.open(mic.track, "own", this.question?.ask ? `ask-${this.question.ask}` : null);
    call.want(question && ((asks && reader.you?.place === "asking") || (["paused", "ended"].includes(reader.place) && call.inside)) ? "own" : null);
    call.voices.hush(!question);
  }

  /** Now it is known by which number Svaram speaks of this question. */
  number(ask) {
    this.reader.question = { ...this.question, ask };
    if (this.question.phase === "thinking") this.call.tell({ t: "done", ask }); // pressed before it had a number
  }

  told(message) {
    const { reader, question } = this;
    if (!question || message.ask !== question.ask) return;
    if (message.t === "quiet") return void this.stop();
    reader.question = heard(question, message, Date.now());
    if (message.t === "heard" && message.text) this.rest.stir(); // words count like a press
    if (reader.way === "eye") this.toldByEye(message);
    else if (message.t === "failed") this.failed(question);
    reader.draw();
  }

  toldByEye({ t }) {
    if (t === "thinking") this.shut();
    if (t === "answer") this.finish();
    if (t === "failed") this.failed(this.question);
  }

  /** It cannot hear, ask or speak now. While she asks, the way on is the field. */
  failed({ phase, heard: words }) {
    if (phase === "answer") return this.reader.complain();
    if (phase === "listening") this.leave(field(words, "did_not_work"));
  }

  /** The answer is there and she reads it: the call is over, and she is at the text again. */
  finish() {
    this.shut();
    this.back();
    this.reader.tell("pause");
  }

  /** The microphone off, and what stands on the screen stays. */
  silence() {
    this.shut();
    if (this.question?.phase === "listening") return this.stop();
    if (this.reader.place === "asking" && this.reader.way === "ear") this.finish();
    return this.reader.draw();
  }

  /** The question is gone: where it was asked from. */
  stop() {
    return this.leave(null);
  }

  /** From asking aloud to something else: `question` is what stands there then. */
  leave(question) {
    const { reader } = this;
    this.hush();
    this.shut();
    const told = reader.place === "asking";
    if (told) this.back();
    reader.question = question;
    return told ? reader.tell("pause") : reader.draw();
  }

  /** Talking has ended in the middle of it, and not by her: what was heard stands in the field, for one press to send. */
  ended(words = null) {
    const { reader, question } = this;
    if (!question) return;
    const told = reader.you?.place === "asking";
    this.shut();
    this.back();
    const said = question.phase === "listening" ? question.heard : question.question;
    if (words === NO.all) reader.question = no(words);
    else if (question.phase !== "answer") reader.question = said ? field(said, words) : this.instead(words);
    if (told) reader.tell("pause");
    else reader.draw();
  }

  // The microphone

  shut() {
    this.mic.close();
    this.call.speech.close();
  }

  /** Svaram is silent, if there. What was still to be told belongs to a question that is over. */
  hush() {
    const { call } = this;
    call.unsaid = [];
    if (this.question && call.inside && call.people.size > 0) call.tell({ t: "hush" });
  }

  /** The microphone and the call. */
  close() {
    this.hush();
    this.shut();
    this.call.want(null);
  }

  micChanged() {
    if (this.mic.state === "refused") return void this.leave(field(this.typed, null, this.mic.why)); // she can type at once
    if (this.mic.state === "off" && this.reader.place === "asking") this.silence(); // unplugged, or the phone took it
    this.follow();
    this.reader.draw();
  }

  /** The call broke. */
  lost() {
    if (this.reader.place !== "asking") return this.call.want(null);
    if (this.question?.phase === "listening") this.ended();
  }

  /** Nobody has heard what she said. */
  unheard() {
    this.leave(field("", "did_not_work"));
  }

  /** Looks at the clock: a call that nobody uses is let go. */
  look() {
    const speaks = this.mic.state === "open" && this.call.people.size > 0;
    if (this.rest.begins(this.call.wanted, speaks)) this.stop();
  }
}
