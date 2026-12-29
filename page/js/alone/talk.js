// A question aloud: her microphone, the call with Svaram, and what comes back. The microphone hears only while she holds the press (`../hold.js`): one hold is one question, and letting go completes it. By ear Svaram says the
// answer; by eye it is read. Between two holds no microphone is open: whatever is said in the room then is nobody's question.

import { Call } from "../call.js";
import { Microphone } from "../mic.js";
import { Rest } from "../rest.js";
import { NO, aloud, done, field, heard, isTypedOnly, no, ready } from "./question.js";

const BLINK = 350; // milliseconds: a hold that is shorter is a press, as she is used to it, and asks nothing
const LONGEST = 30000; // so long one question may be: a finger that has fallen asleep on it keeps no microphone open
const EAR_CATCHES_UP = 700; // from the moment at which Svaram's ear is there: what was said before the call stood reaches it first
const NO_WORD_FOR = 15000; // after she has let go: then nobody has heard her

export class Talk {
  constructor(reader) {
    this.reader = reader;
    this.isHeld = false; // she holds the press
    this.ear = null; // {ask, at}: since when Svaram's ear is there for a press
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

  /** To the screen on which she holds the press. It opens no microphone and no call. */
  comes() {
    const { reader } = this, { place, question: was } = reader;
    this.typed = was?.how === "typed" && was.phase === "field" ? was.text : ""; // they stand in the field again if the phone gives no microphone
    reader.said.stop();
    this.call.voices.wake(); // in this tap, for a finger that only rests allows no sound
    this.call.prepare();
    if (place === "reading") reader.pause();
    return this.leave(ready());
  }

  /** She holds the press: the book falls silent, then the microphone is asked for. */
  async start() {
    const { reader } = this;
    const begun = (this.began = performance.now());
    this.from = reader.place;
    this.hush();
    this.shut();
    this.isHeld = true;
    reader.book.stop();
    reader.said.stop();
    this.call.voices.wake();
    this.call.prepare();
    this.rest.stir();
    this.mic.open("ask");
    setTimeout(() => this.began === begun && this.isHeld && this.closesByItself(), LONGEST);
    Object.assign(reader, { place: "asking", question: aloud() });
    const { turn } = reader.question;
    const why = await reader.tell("ask");
    if (this.question?.turn === turn && (why || reader.you?.place !== "asking")) this.refused(why);
  }

  /** She lets go: the question is complete. From this moment on nothing more of the room is heard. */
  letGo() {
    if (!this.isHeld) return;
    this.isHeld = false;
    const { reader, mic, question } = this;
    if (question?.phase !== "listening" || question.waits) return; // it was over already
    if (mic.state === "asking") return void reader.draw(); // the phone asks her first: `micChanged`
    if (mic.state !== "open" || performance.now() - this.began < BLINK) return void this.leave(ready("keep"));
    mic.deafen();
    this.typed = "";
    reader.question = { ...question, ...done(question, Date.now()) };
    this.completes();
    const { turn } = question;
    setTimeout(() => this.question?.turn === turn && this.question.phase === "thinking" && this.question.q === null && this.nobodyHeard(), NO_WORD_FOR);
    reader.draw();
  }

  closesByItself() {
    this.letGo();
    if (this.question?.phase === "thinking") this.reader.change({ notice: "hold_long" });
  }

  /** "Done", as soon as Svaram's ear is there and what was said before the call stood has come to it. */
  completes() {
    const { question, ear } = this;
    if (question?.phase !== "thinking" || question.q !== null || question.ask === null || ear?.ask !== question.ask) return;
    const { ask } = question;
    setTimeout(() => this.question?.ask === ask && this.question.q === null && this.call.tell({ t: "done", ask }), Math.max(0, ear.at + EAR_CATCHES_UP - performance.now()));
  }

  /** What Svaram had written down of it stands in the field, for one press to send. */
  nobodyHeard() {
    this.leave(field(this.question.question, "did_not_work"));
  }

  refused(why) {
    const { reader } = this;
    const words = NO[why];
    this.shut();
    this.back();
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
    if (mic.state === "open") call.speech.open(mic.track, "own", this.question?.ask ? `held-${this.question.ask}` : null);
    call.want(question && ((asks && reader.you?.place === "asking") || (["paused", "ended"].includes(reader.place) && call.inside)) ? "own" : null);
    call.voices.hush(!question);
  }

  /** Now it is known by which number Svaram speaks of this question. */
  number(ask) {
    this.reader.question = { ...this.question, ask };
    this.completes(); // she had let go before it had a number
  }

  told(message) {
    const { reader, question } = this;
    if (message.t === "ear" && message.open) this.ear = { ask: message.ask, at: performance.now() };
    if (!question || question.waits || message.ask !== question.ask) return;
    if (message.t === "ear") return this.completes();
    if (message.t === "nothing") return void this.leave(ready("nothing"));
    if (message.t === "heard" && !this.isHeld) return; // whatever it is, it was not said into a press that is held
    if (message.t === "quiet") return void this.stop();
    reader.question = heard(question, message, Date.now());
    if (message.t === "heard" && message.text) this.rest.stir(); // words count like a press
    if (message.t === "thinking") this.shut();
    if (message.t === "answer" && reader.place === "asking") this.finish();
    if (message.t === "failed") this.failed(question);
    reader.draw();
  }

  /** It cannot hear, ask or speak now. While she asks, the way on is the field. */
  failed({ phase, q, heard: words }) {
    if (phase === "answer") return this.reader.complain();
    if (phase === "thinking" && q === null) return this.nobodyHeard();
    if (phase === "listening") this.leave(field(words, "did_not_work"));
  }

  /** The answer is there: she is where she asked from again. By eye the call is over; by ear it stays for as long as Svaram says it. */
  finish() {
    this.shut();
    this.back();
    this.reader.tell("pause");
  }

  /** The microphone off, and what stands on the screen stays. */
  silence() {
    this.shut();
    if (this.question?.phase === "listening") return this.stop();
    if (this.question?.phase === "thinking" && this.question.q === null) return this.nobodyHeard();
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
    this.isHeld = false;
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
    if (this.mic.state === "open" && !this.isHeld) return void this.leave(ready("keep")); // the phone has asked her first, and her finger was needed for that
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
