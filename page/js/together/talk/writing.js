// A question to Svaram in letters, in a club's talk and at the open evening: for whoever's phone gives no microphone, or who would rather not speak. What she types stays in the
// field until Svaram has taken it, and goes to Svaram's own place in the call: to no other page and not to the server. A part of the talk's model (`model.js`).

const TAKEN_WITHIN = 12000; // milliseconds: Svaram has it by then, or it did not work
const ANSWERED_WITHIN = 30000; // and so long after that; then her words stand in the field again
const SIGN_OF_LIFE = 20000; // milliseconds: while letters come, the server hears so often that somebody is there

export class Writing {
  constructor(club) {
    this.club = club;
    this.over();
  }

  /** The talk is over, or another one: nothing of it stays. */
  over() {
    // `why`: what the phone said to the microphone (`mic.js`), or null where she chose to type; `isOf`: which press led here, "talk" or "ask"; `words`: what stands in the field;
    // `sent`: {q, isTaken, words} of a question that has no answer yet, or null; `high`: how high the field has grown
    Object.assign(this, { isOpen: false, why: null, isOf: "ask", words: "", sent: null, high: 0 });
  }

  /** The field, with what may stand in it already. Her microphone is closed: nothing that is said meanwhile is a remark. */
  open({ why = null, isOf = "ask" } = {}) {
    const { club } = this;
    club.closeMic();
    club.discussion.takesBack("ask");
    Object.assign(this, { isOpen: true, why, isOf, signed: Date.now() });
    club.isTyping(true);
    club.draw();
  }

  /** The arrow back. Her words wait for her. */
  close() {
    if (!this.isOpen) return;
    if (this.sent) this.comesBack();
    this.isOpen = false;
    this.club.isTyping(false);
    this.club.draw();
  }

  /** "Again": the phone is asked for the microphone once more, by the press that led here. In the tap itself. */
  speak() {
    const { club, isOf } = this;
    this.close();
    if (isOf === "ask") return club.discussion.ask();
    club.mic.open("talk");
    club.draw();
  }

  /** A letter more, or less. */
  types(words) {
    this.words = words;
    if (Date.now() - this.signed < SIGN_OF_LIFE) return;
    this.signed = Date.now();
    this.club.isTyping(true);
    this.club.pressed();
  }

  send() {
    const { club } = this, words = this.words.trim();
    if (!words || this.sent) return;
    const [q] = crypto.getRandomValues(new Uint32Array(1)), sent = { q, words, isTaken: false };
    this.sent = sent;
    club.send("call_svaram", {}, { quietly: true });
    club.call.tell({ t: "ask", q, text: words }); // it waits until Svaram is there
    this.waits(sent, TAKEN_WITHIN);
    club.draw();
  }

  /** For what has to come: Svaram's word that it has it, or then its answer. */
  waits(sent, within) {
    const { isTaken } = sent;
    setTimeout(() => {
      if (this.sent !== sent || sent.isTaken !== isTaken) return;
      this.comesBack();
      this.club.complain();
      this.club.draw();
    }, within);
  }

  /** It has no answer, and none is waited for: her words stand in the field, and nothing of it is on its way any more. */
  comesBack() {
    this.club.discussion.takesBack("ask");
    if (!this.isOpen) this.club.isTyping(true);
    Object.assign(this, { isOpen: true, sent: null });
  }

  // From Svaram

  told({ t, q, kind }) {
    const { sent } = this;
    if (t === "cannot") return this.over();
    if (!sent) return;
    if (t === "taken" && q === sent.q) this.isTaken(sent);
    else if (t === "failed") this.comesBack();
    else if (t === "says" && kind !== "fact" && sent.isTaken) Object.assign(this, { sent: null, words: "" });
  }

  isTaken(sent) {
    sent.isTaken = true;
    this.isOpen = false;
    this.club.isTyping(false);
    this.waits(sent, ANSWERED_WITHIN);
  }
}
