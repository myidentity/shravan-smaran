// How the page keeps its sound, its microphone and its call in step with where the person is: one part of the page's model (`club.js`), which has everything
// that these methods read.

const IN_THE_BOOK = ["reading", "paused", "asking"];

export class InStep {
  // Keeping in step

  /** Brings sound, microphone and call to where the server says she is. While a press waits, that press leads. */
  follow() {
    if (this.you) this.book.use(this.nights.get(this.you.language, this.nightNumber));
    if (this.waiting === 0 && this.you && !this.replaced) {
      const { place } = this.you;
      const purpose = place === "room" ? "talk" : place === "asking" ? "ask" : null;
      if (this.mic.state !== "off" && this.mic.purpose !== purpose) this.closeMic();
      if (!["paused", "asking"].includes(place) || (place === "paused" && this.unanswerable())) this.asking = null;
      this.followBook(place);
      if (this.state.enough && place === "asking") return void this.stopAsking();
      if (this.state.enough || this.waitsAlone) this.closeMic();
      this.call.want(this.rest.asleep || this.state.enough ? null : this.callFor(place));
    }
    this.speak();
    this.draw();
  }

  /** The call that goes with a place: the club's in its room, her own with the book. */
  callFor(place) {
    if (this.waitsAlone) return null;
    return place === "room" ? "club" : IN_THE_BOOK.includes(place) ? "own" : null;
  }

  /** She was still speaking when the microphone went: nothing of it is worth keeping on the screen. */
  unanswerable = () => this.asking?.phase === "listening" && this.asking.note !== "failed";

  followBook(place) {
    if (!IN_THE_BOOK.includes(place)) {
      this.still = false;
      this.line = this.you.line;
      return this.book.stop();
    }
    if (!this.book.playing) this.line = this.book.finished ? this.line : this.you.line;
    if (place === "reading") {
      if (this.still) this.standStill();
      else if (this.book.finished) this.ended();
      else if (!this.book.playing || this.book.once !== null) this.read(this.line);
      return;
    }
    this.still = false;
    if (this.book.once === null) this.book.stop();
    if (place === "asking" && !this.asking) this.standStill();
  }

  /** The book is silent here, and the server does not know it yet. */
  async standStill() {
    if (this.telling) return;
    this.telling = true;
    await this.connection.press("pause", { line: this.line });
    this.telling = false;
  }

  /** From the beginning of a line, and on. While the lines of its night have not come nothing is heard: the sound that is there is that of the night before. */
  read(line) {
    Object.assign(this, { line, still: false, held: false });
    if (this.nights.known(this.you.language, this.nightNumber)) this.book.play(line);
  }

  /** The open microphone goes to the room it was opened for, as soon as that room and its name are known. */
  speak() {
    if (this.asking && this.asking.ask === null && this.waiting === 0 && this.you?.ask) {
      this.asking = { ...this.asking, ask: this.you.ask };
      if (this.asking.phase === "thinking") this.call.tell({ t: "done", ask: this.you.ask }); // pressed before it had a number
    }
    if (this.mic.state === "open") {
      const talk = this.mic.purpose === "talk";
      const name = talk ? this.discussion.track : this.asking?.ask ? `ask-${this.asking.ask}` : null;
      this.call.speech.open(this.mic.track, talk ? "club" : "own", name);
    }
    this.call.voices.hush(this.you?.place !== "room" && !this.asking);
  }

  /** Where the phone gives no microphone in a talk, she can type at once. */
  micChanged() {
    if (this.mic.state === "refused" && this.discussion.canType) return this.discussion.writing.open({ why: this.mic.why, isOf: this.discussion.asksBy(this.mic.turn) ? "ask" : "talk" });
    if (this.mic.state === "off") this.micGone();
    this.speak();
    this.draw();
  }

  /** The microphone closed by itself: it was unplugged, the phone took it, or the call broke. */
  micGone() {
    this.call.speech.close();
    if (this.asking && this.you?.place === "asking") this.connection.press("pause");
    if (this.asking?.phase === "listening") this.asking = null;
  }

  callLost() {
    if (this.mic.state !== "open") return;
    this.mic.close();
    this.micChanged();
  }

  /** Nobody has heard what she said: better to say so than to leave the microphone open for nothing. */
  unheard() {
    this.callLost();
    this.complain();
    this.draw();
  }
}
