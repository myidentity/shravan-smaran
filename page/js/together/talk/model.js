// The club's talk, on this page: what is said of it in the call (`server/MESSAGES.md`, "Data messages in a discussion"), and what
// that means for this page's microphone. Whether one is open, and how far it goes, stands in the server's `state`.

import { hear, NOTHING, QUIET } from "./told.js";
import { Writing } from "./writing.js";

const ANSWERS_WITHIN = 12000; // milliseconds after "Ask Svaram": Svaram knows of it by then, or it did not work
const LAST_WORDS = 5000; // after "Done": Svaram has written the last words down by then, and the microphone need not wait any longer
const THINKS_AT_MOST = 12000; // it never thinks for so long: a word of its own was lost on the way
const A_LINE_STAYS = 30000; // what somebody said: by then the talk has gone on
const IS_READ = 8000; // what is said to her once: so long nothing takes its place

export class Discussion {
  /** `club` is the page's one model. */
  constructor(club) {
    this.club = club;
    this.number = null; // of the talk that all this belongs to
    this.said = NOTHING; // what Svaram has told: see told.js
    this.room = null; // the call in which it was told
    this.mine = null; // this reader's own question to Svaram: see `ask`
    this.isRead = false; // what became of it, or that her microphone has closed, has stood there long enough: what somebody says may take its place
    this.writing = new Writing(club); // and the same in letters
  }

  /** The open one as the server tells it, or null. */
  get open() {
    return this.club.state?.discussion ?? null;
  }

  /** The name of the track that her microphone gets in the club's room: Svaram hears only those of this talk. */
  get track() {
    return this.open ? `talk-${this.open.number}` : "talk";
  }

  /** The same as it stands now. Whom it hears and what it is about to say is known only for as long as it is there. */
  get now() {
    const { call } = this.club;
    return call.svaram.here && call.room === this.room ? this.said : { ...this.said, ...QUIET };
  }

  /** The call has broken off, and is being looked for. */
  get isCut() {
    const { wanted, inside, fails } = this.club.call;
    return wanted === "club" && inside !== "club" && (this.room !== null || fails > 1);
  }

  /** This reader's own question while it is open. It ends with the microphone it was asked through, however that closes. */
  get asks() {
    const { mic } = this.club;
    return this.asksBy(mic.turn) && ["asking", "open"].includes(mic.state) ? this.mine : null;
  }

  /** Whether it was for a question to Svaram that she opened the microphone this time. */
  asksBy = (turn) => this.mine?.turn === turn;

  /** Svaram takes a question today, so she can type it. */
  get canType() {
    return this.number !== null && !this.now.cannot && !this.club.state.enough;
  }

  /** After every `state` of the server's, before sound, microphone and call are brought to where she is. */
  follow() {
    const number = this.club.you?.place === "room" && this.open ? this.open.number : null;
    if (number !== this.number || this.club.state.enough) this.writing.over();
    if (number === this.number) return;
    Object.assign(this, { number, said: NOTHING, room: null, mine: null });
    // Whoever comes in is muted, and a microphone from before the talk is closed: Svaram hears only what is opened for it to hear.
    if (number !== null) this.club.closeMic();
  }

  /** A message of Svaram's in the club's room. One that names another talk came too late and is let go, and so is what became of a
   * question that she has taken back. */
  told(message) {
    const { club } = this;
    if (this.number === null || (message.discussion ?? this.number) !== this.number) return;
    if (message.t === "nothing" && !this.asks) return;
    if (message.t === "put_across" && !this.isAnother(message.person)) return;
    const { across } = this.said;
    this.said = hear(this.now, message);
    this.room = club.call.room;
    if (this.said.across !== across) this.staysAWhile();
    if (["nothing", "failed"].includes(message.t)) this.isToBeRead();
    this.writing.told(message);
    if (message.t === "heard") club.rest.stir(); // words count like a press
    if (message.t === "asked" && message.person === club.you.id) club.kept.set("asked", true);
    if (message.t === "asked" && message.person === club.you.id && this.asks) this.mine.known = true;
    if (message.t === "thinking") this.thinksNotForEver();
    if (this.ends(message)) this.finish();
    if (message.t === "quiet") this.closeQuiet();
    club.draw();
  }

  /** After every change of the call. What somebody said goes when they go. When Svaram leaves, what it was about to say goes with it for good, and so does a question that waits for it only. */
  look() {
    if (this.said.across && !this.isAnother(this.said.across.person)) this.letGo();
    if (this.club.call.svaram.here) return;
    this.said = { ...this.said, ...QUIET };
    if (this.asks?.done) this.finish();
  }

  /** Whether her own question is over. Before Svaram knew of it, "nobody asks" was said of somebody else. */
  ends({ t, person }) {
    return ["nothing", "failed", "cannot"].includes(t) || (t === "asked" && !person && this.asks?.known);
  }

  /** Sixty quiet seconds: Svaram hears her no more, and nobody else shall without knowing it. */
  closeQuiet() {
    this.mine = null;
    if (this.club.mic.state === "off") return;
    this.club.closeMic();
    this.club.wasLong = true;
    this.isToBeRead();
  }

  /** Somebody else who is in the call now. */
  isAnother = (person) => person !== this.club.you?.id && this.club.call.people.has(`p-${person}`);

  /** What somebody said, in this reader's language: each line has a time of its own. */
  staysAWhile() {
    clearTimeout(this.stays);
    this.stays = setTimeout(() => (this.letGo(), this.club.draw()), A_LINE_STAYS);
  }

  /** What was to be read once, and in whose place it stood, does not come back. */
  letGo() {
    const wasTaken = this.isRead && !this.writing.isOpen;
    this.said = { ...this.said, across: null, note: wasTaken ? null : this.said.note };
    if (wasTaken) this.club.wasLong = false;
  }

  /** What became of her own question, and that her microphone has closed by itself, is said once; both were so a moment ago, and are not what is wrong now. */
  isToBeRead() {
    this.isRead = false;
    clearTimeout(this.reads);
    this.reads = setTimeout(() => ((this.isRead = true), this.club.draw()), IS_READ);
  }

  /** What Svaram said last hangs there no more. */
  takeDown() {
    this.said = { ...this.said, words: null };
  }

  // Her own question

  /** What Svaram has not been told yet, for it was not there, is not told any more. */
  takesBack(t) {
    const { call } = this.club;
    call.unsaid = call.unsaid.filter((message) => message.t !== t);
  }

  /** "Ask Svaram", in the tap: the microphone first, before anything is awaited. `opened`: it was closed before, and will be again. */
  async ask() {
    const { club } = this;
    const opened = club.mic.state !== "open";
    const ready = opened ? club.mic.open("talk") : null;
    const mine = { turn: club.mic.turn, opened, known: false, done: false };
    this.mine = mine;
    this.said = { ...this.said, note: null };
    club.send("call_svaram", {}, { quietly: true });
    await ready;
    if (this.asks !== mine) return;
    club.call.tell({ t: "ask" }); // it waits until Svaram is there
    setTimeout(() => this.asks === mine && !mine.known && this.giveUp(), ANSWERS_WITHIN);
  }

  /** "Done". The microphone waits for Svaram, who is still writing down the last words. */
  finishAsking() {
    const mine = this.asks;
    if (!mine) return;
    this.club.call.tell({ t: "done" });
    mine.done = true;
    if (!mine.known) return this.finish();
    setTimeout(() => this.asks === mine && (this.finish(), this.club.draw()), LAST_WORDS);
  }

  /** Svaram has not answered at all. What is still on its way to it is taken back. */
  giveUp() {
    this.club.call.tell({ t: "done" });
    this.finish();
    this.club.complain();
    this.club.draw();
  }

  /** The microphone goes back to how it was before the question. */
  finish() {
    const mine = this.asks;
    this.mine = null;
    if (mine?.opened) this.club.closeMic();
  }

  thinksNotForEver() {
    clearTimeout(this.thinks);
    this.thinks = setTimeout(() => {
      this.said = { ...this.said, thinking: false };
      this.club.draw();
    }, THINKS_AT_MOST);
  }
}
