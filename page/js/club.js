// The page's one model: the server's last word, and what only this page knows. It keeps the sound, the microphone and
// the call in step with where the person is.

import { hear, newQuestion } from "./asking.js";
import { Line } from "./alone/line.js";
import { Call } from "./call.js";
import { Cards } from "./cards/model.js";
import { phoneLanguage } from "./languages.js";
import { Letters } from "./letters/model.js";
import { Microphone } from "./mic.js";
import { Nights } from "./night.js";
import { Rest } from "./rest.js";
import { Book } from "./sound.js";
import { Discussion } from "./together/talk/model.js";

const IN_THE_BOOK = ["reading", "paused", "asking"];
const TROUBLE_STAYS = 8000;
const READY = ["en", "kn"]; // until the server has said which

export class Club {
  constructor({ address, link, page, inviter, kept, draw }) {
    Object.assign(this, { link, kept, inviter, draw });
    this.state = null;
    this.came = 0; // when the last state came: its "left" times count from here
    this.page = null; // what the club's page said last: `state.page`
    this.aside = null; // what stands in its place: see together/page_presses.js
    this.name = "";
    this.noClub = false;
    this.full = false; // twelve people have been in this club, and she is not one of them
    this.chosen = null; // the language she has pressed for
    this.replaced = false; // a newer page is hers
    this.wish = null; // the place she has pressed for, until the server answers
    this.busy = null; // the press that waits for its answer
    this.waiting = 0;
    this.trouble = false;
    this.typing = false; // the phone's keyboard is open over the way in
    this.wasLong = false; // her microphone was closed because it had been open for the longest time
    this.asking = null; // see asking.js
    this.still = false; // she has stopped the book, whatever the server knows of it
    this.held = false; // the phone does not let the book be heard
    this.ending = false; // the server is being told that the last line is over
    this.line = null; // the line marked on this screen
    this.rest = new Rest(); // whether her call is let go, because nobody uses it
    this.seen = new Map(); // identity in a call: who that is, of everybody this page has been told of
    this.untold = false; // she has pressed something, and the server has not heard of it
    this.nights = new Nights(() => this.follow());
    this.book = new Book({
      moved: () => this.moved(),
      ended: () => this.ended(),
      heldBack: (yes) => this.change({ held: yes }),
    });
    this.mic = new Microphone(() => this.micChanged());
    this.call = new Call({
      pass: (room) => this.connection.press("pass", { room }),
      changed: () => (this.discussion.look(), this.draw()),
      told: (message) => (this.call.inside === "club" ? this.discussion.told(message) : this.told(message)),
      lost: () => this.callLost(),
      unheard: () => this.unheard(),
    });
    this.discussion = new Discussion(this); // the club's talk
    this.letters = new Letters(this); // what they wrote to each other, where the club writes
    this.connection = new Line({ address, hello: () => this.hello(link, page), hear: (message) => this.take(message) });
    this.cards = new Cards({
      line: this.connection, ask: (t, more) => this.connection.ask(t, more), place: () => this.place, there: () => this.you?.place,
      comeBack: () => this.replaced && this.comeBack(), draw: () => this.draw(),
    });
  }

  hello(link, page) {
    const said = { link, page };
    if (this.kept.get("secret")) said.secret = this.kept.get("secret");
    if (this.inviter) said.inviter = this.inviter;
    return said;
  }

  // Reading the model

  get you() {
    return this.state?.you ?? null;
  }

  /** Where she is, as her own screen shows it. */
  get place() {
    if (!this.you || this.replaced) return "door";
    return this.wish ?? (this.you.place === "asking" && !this.asking ? "paused" : this.you.place);
  }

  /** She has been inside before: the door does not ask for her name again. */
  get isKnown() {
    return Boolean(this.you?.inviter || this.you?.name || this.kept.get("been"));
  }

  /** The others who are in the room, and whoever is in its call all the same: nobody listens unseen. */
  get here() {
    const { people } = this.state;
    const here = people.filter((person) => person.place === "room");
    const shown = new Set(here.map((person) => `p-${person.id}`));
    const inside = this.call.inside === "club" ? [...this.call.people.keys()] : [];
    return [...here, ...inside.filter((identity) => !shown.has(identity)).map((identity) => this.whoIs(identity))];
  }

  /** In the room of a club that reads apart, and nobody else has come: no call is open for one alone. */
  get waitsAlone() {
    const { club, people, you } = this.state;
    return club.kind === "apart" && you?.place === "room" && !people.some(({ place }) => place === "room");
  }

  whoIs(identity) {
    const id = Number(identity.replace("p-", "")) || 1;
    return this.seen.get(identity) ?? { id, name: "", colour: id, inviter: false, place: "door" };
  }

  /** The inviter's own address, or the inviter themselves. */
  get isInviter() {
    return Boolean(this.you ? this.you.inviter : this.inviter);
  }

  get languages() {
    return this.state?.languages.ready ?? READY;
  }

  /** The language this page is shown in: on the way in the one pressed for, or the phone's. */
  get language() {
    const pressed = this.place === "door" ? this.chosen : null;
    return pressed ?? this.you?.language ?? phoneLanguage(this.languages);
  }

  get night() {
    return this.nights.get(this.language);
  }

  /** What is left of a time the server gave with its last word, in milliseconds. */
  left(ms) {
    return ms - (Date.now() - this.came);
  }

  change(some) {
    Object.assign(this, some);
    this.draw();
  }

  // From the server

  take(message) {
    if (message.t === "who") this.kept.set("secret", message.secret);
    else if (message.t === "state") this.takeState(message);
    else if (message.t === "cards") this.cards.take(message);
    else if (message.t === "no_club") this.change({ noClub: true });
    else if (message.t === "full") this.change({ full: true });
    else if (message.t === "replaced") this.giveUp();
    else if (message.t === "letters") this.letters.take(message);
    else if (message.t === "left") this.hasLeft();
  }

  /** She has left this club: the phone forgets it, and her own book is at `/`. `leaving`: what `together/main.js` gives for it. */
  hasLeft() {
    this.connection.close();
    this.leaving?.();
  }

  takeState(state) {
    const first = !this.connection.greeted;
    const before = this.state;
    Object.assign(this, { state, came: Date.now(), replaced: false, noClub: false });
    if (state.page) this.page = state.page;
    if (state.you?.name && !this.name) this.name = state.you.name;
    for (const person of state.people) this.seen.set(`p-${person.id}`, person);
    if (this.isCalled(before)) this.stir();
    this.discussion.follow(before);
    this.cards.hear(state.cards);
    this.follow();
    if (first) setTimeout(() => this.catchUp()); // after this hello is over
  }

  /** Somebody has pressed something that wants her in the call: in the room, or by taking her along. */
  isCalled(before) {
    const { stirred, you } = this.state;
    return Boolean(stirred && stirred !== before?.stirred) || (["room", "reading"].includes(you?.place) && you.place !== before?.you?.place);
  }

  /** What the server could not hear while the line was lost. */
  catchUp() {
    this.cards.connected();
    if (this.letters.night !== null) this.letters.show(this.letters.night); // a new line is told no letters unasked
    if (this.you?.place === "reading" && this.book.playing) this.connection.tell("at", { line: this.line });
    if (this.untold) this.untold = !this.connection.tell("stir");
  }

  /** A newer page of hers has taken over: this one falls silent and does not come back by itself. */
  giveUp() {
    this.connection.close();
    this.call.want(null);
    this.silence();
    this.change({ replaced: true, wish: null });
  }

  /** Connects again, on her press. True once the server has said where she is. */
  async comeBack() {
    Object.assign(this, { busy: "come_in", trouble: false });
    this.draw();
    this.connection.open({ fresh: true });
    const there = await this.connection.greeting();
    Object.assign(this, { busy: null });
    if (!there) this.complain();
    this.draw();
    return there;
  }

  /** In a tap: everything that is to be heard later is made ready. */
  wakeSound() {
    this.book.wake();
    this.call.voices.wake();
  }

  /** In a tap that leads in. */
  wake() {
    this.wakeSound();
    this.call.prepare();
  }

  /** She has pressed something: her call is wanted, also one that was at rest. */
  pressed() {
    this.untold = !this.connection.tell("stir");
    this.wasLong = false;
    if (this.stir()) this.follow();
  }

  /** A sign of life, hers or somebody else's: the call is wanted now, not after a pause. True when it was at rest. */
  stir() {
    this.call.hurry();
    return this.rest.stir();
  }

  /** Looks at the clock: a call that nobody uses is let go, and with it a microphone that nobody hears. */
  look() {
    const { mic, call } = this;
    const speaks = mic.state === "open" || (call.inside === "club" && [...call.people.values()].some((person) => person.mic));
    if (!this.rest.begins(call.wanted, speaks && call.people.size > 0)) return;
    this.wasLong = mic.state === "open" && this.rest.wasLong;
    if (this.you.place === "asking") return void this.stopAsking();
    this.closeMic();
    this.asking = null; // Svaram goes home: an answer could not be said again
    this.follow();
  }

  silence() {
    this.cards.close();
    this.book.stop();
    this.closeMic();
    this.asking = null;
  }

  /** Svaram is silent, if there. What was still to be told belongs to a question that is over. */
  hush() {
    this.call.unsaid = [];
    if (this.asking && this.call.people.size > 0) this.call.tell({ t: "hush" });
  }

  closeMic() {
    this.mic.close();
    this.call.speech.close();
  }

  // Keeping in step

  /** Brings sound, microphone and call to where the server says she is. While a press waits, that press leads. */
  follow() {
    if (this.you) this.book.use(this.nights.get(this.you.language));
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

  /** From the beginning of a line, and on. */
  read(line) {
    Object.assign(this, { line, still: false, held: false });
    this.book.play(line);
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

  micChanged() {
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

  // The book moves on

  moved() {
    const { book, night } = this;
    if (book.playing && book.once === null) {
      const line = Math.max(night.lineAt(book.second), this.line);
      if (line !== this.line) {
        this.line = line;
        this.rest.stir();
        this.connection.tell("at", { line });
      }
    }
    const mark = `${this.line} ${this.piece?.()} ${book.playing}`;
    if (mark !== this.mark) this.change({ mark });
  }

  /** After the last line the server brings her to the night's end; it is told until it has. */
  async ended() {
    if (this.ending) return;
    this.ending = true;
    this.line = this.night.last;
    this.connection.tell("at", { line: this.line });
    await this.send("ended", {}, { quietly: true });
    setTimeout(() => {
      this.ending = false;
      if (this.book.finished) this.follow();
    }, 2000);
  }

  // From Svaram

  told(message) {
    const before = this.asking;
    if (!before || message.ask !== before.ask) return;
    if (message.t === "quiet") return void this.stopAsking();
    this.asking = hear(before, message, Date.now());
    if (message.t === "heard" && message.text) this.rest.stir(); // words count like a press
    if (message.t === "failed" && this.asking.phase === "listening") this.shutMic();
    if (message.t === "failed" && this.asking.phase === "answer") this.complain();
    this.draw();
  }

  // A press that the server has to hear of

  /** Sends it, and says so on the screen when it did not work. `wish` is the place it leads to, `then` what changes on
   * this page when it worked. */
  async send(t, more = {}, { wish = null, then = {}, quietly = false } = {}) {
    this.waiting++;
    this.wish = wish;
    if (!quietly) Object.assign(this, { busy: t, trouble: false });
    this.speak();
    this.draw();
    const answer = await this.connection.press(t, more);
    this.waiting--;
    if (answer) this.change(then);
    if (this.waiting === 0) Object.assign(this, { wish: null, busy: null });
    if (!answer && !quietly && !this.replaced) this.complain();
    this.follow();
    return answer;
  }

  complain() {
    this.trouble = true;
    clearTimeout(this.calm);
    this.calm = setTimeout(() => this.change({ trouble: false }), TROUBLE_STAYS);
  }

  /** In the tap itself: first the book falls silent, then the microphone is asked for. */
  startAsking() {
    this.book.stop();
    this.still = true;
    this.mic.open("ask");
    this.call.speech.close();
    this.asking = newQuestion();
  }

  /** The microphone off, the question on the screen gone: the paused book. */
  stopAsking() {
    this.asking = null;
    this.closeMic();
    return this.send("pause", {}, { wish: "paused" });
  }

  /** The microphone off, and what stands on the screen stays. */
  shutMic() {
    this.closeMic();
    if (this.you.place === "asking") return this.send("pause", {}, { quietly: true });
    this.draw();
  }
}
