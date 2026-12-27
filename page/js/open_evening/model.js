// The page of the open evening: a club's page (`../club.js`) whose people are the visitor and three whom the app plays. What is different stands here: its hello, the first
// screen, that no call is open before the talk, and the turns of the three. On its first screen the shelf of clubs stands too (`../clubs/`).

import { Club } from "../club.js";
import { Clubs } from "../clubs/model.js";
import { phoneLanguage } from "../languages.js";
import { Starting } from "../starting/model.js";
import { Turns } from "./turns.js";

const COMES_WITHIN = 8000; // milliseconds in the talk without Svaram: then it is sent for once more

export class Evening extends Club {
  /** `startsClubs`: whether a club can be started on this page (starts.js). */
  constructor({ startsClubs, ...how }) {
    super(how);
    Object.assign(this, { startsClubs, visit: null, missing: null });
    this.starting = new Starting({ line: this.connection, draw: () => this.draw(), language: () => this.language }); // a club of her own
    this.clubs = new Clubs({
      line: this.connection, ask: (t, more) => this.connection.ask(t, more), language: () => this.language, comeBack: () => this.replaced && this.comeBack(),
      anew: () => this.comeBack(), draw: () => this.draw(),
    });
    this.turns = new Turns({
      changed: () => this.draw(),
      tell: (t, number) => this.call.svaram.here && this.call.tell({ t, number }), // one that comes later begins anew
    });
    const { told } = this.call;
    this.call.told = (message) => (message.t === "turn" ? this.hearTurn(message) : told(message));
  }

  hello(_, page) {
    const secret = this.kept.get("secret");
    return { evening: true, page, ...(secret && { secret }) };
  }

  // Reading the model

  get languages() {
    return this.state?.languages.ready ?? this.visit?.languages ?? super.languages;
  }

  /** The visit's own; before it the one she reads in at `/`, or the phone's. */
  get language() {
    return this.you?.language ?? this.visit?.you?.language ?? phoneLanguage(this.languages);
  }

  /** The three have said all they have to say. A page that comes later knows it from the server. */
  get isHers() {
    const { none, last, all } = this.turns;
    return none || (!last && all.length > 0 && this.state.evening.turn >= all.length);
  }

  /** In the club's room there is a call only while the talk is open, and with the book there is none at all. */
  callFor(place) {
    return place === "room" && this.state.discussion ? "club" : null;
  }

  /** An evening has no name in the store, and the three have theirs in every language. */
  callThem(title, names) {
    if (!this.state) return;
    this.state.club.name = title;
    for (const one of this.state.people) one.name = names[one.played - 1] ?? one.name;
  }

  // From the server

  take(message) {
    if (message.t === "visit") this.takeVisit(message);
    else if (message.t === "started") this.starting.link = message.link;
    else if (message.t === "clubs") this.clubs.takes(message);
    else if (message.t === "clubs_found") this.clubs.take(message);
    else super.take(message);
  }

  /** The first screen: she is in no evening. */
  takeVisit(visit) {
    Object.assign(this, { visit, state: null, replaced: false, wish: null, still: false });
    this.starting.takes(visit);
    this.silence();
    this.call.want(null);
    this.connection.greet();
    this.nights.get(this.language);
    this.turns.load(this.language, false);
    this.clubs.takes(visit.shelf); // and draws
  }

  takeState(state) {
    if (state.you?.place !== "room" || !state.discussion) this.turns.reset();
    super.takeState(state);
    this.turns.load(this.language, true);
  }

  hearTurn({ discussion, number }) {
    if (discussion !== this.discussion.number) return;
    this.discussion.takeDown(); // what Svaram said before has been heard and read
    this.turns.told(number);
  }

  // Keeping in step

  follow() {
    super.follow();
    this.bringTheBook();
  }

  /** While they count, the sound is brought to where it will begin. */
  bringTheBook() {
    const { book, night, state } = this;
    if (!state?.count || !night || book.night !== night || book.playing || !book.audio.readyState) return;
    const begins = night.start(this.you.line);
    if (Math.abs(book.audio.currentTime - begins) > 0.05) book.audio.currentTime = begins;
  }

  look() {
    super.look();
    this.clubs.look();
    this.bringTheBook();
    this.sendForSvaram();
  }

  /** Svaram has gone, or never came: without it the three are silent, and nobody answers. */
  sendForSvaram() {
    if (this.call.inside !== "club" || this.call.svaram.here) this.missing = null;
    else if (this.missing === null) this.missing = Date.now();
    else if (Date.now() - this.missing > COMES_WITHIN) {
      this.missing = Date.now();
      this.connection.press("call_svaram");
    }
  }

  wakeSound() {
    super.wakeSound();
    this.turns.wake();
  }

  silence() {
    super.silence();
    this.turns.reset();
  }

  // Her presses

  async joinNow() {
    this.clubs.rest();
    if (this.replaced && !(await this.comeBack())) return;
    this.waiting++;
    this.change({ busy: "join_now", trouble: false });
    const { answer, why } = await this.connection.ask("join_now", { code: this.language });
    this.waiting--;
    this.busy = null;
    if (why === "evening") this.visit = { ...this.visit, open: false, over: true };
    else if (!answer) this.complain();
    this.follow();
  }

  /** From the night's end by way of the first screen: there the evening is behind her. */
  async startAClub() {
    this.clubs.rest();
    if (this.state && !(await this.send("leave", {}, { wish: "door" }))) return;
    if (this.starting.canStart) this.starting.open();
  }

  askSvaram() {
    this.turns.reset(); // in the tap itself; it is said anew after the answer
    return this.discussion.ask();
  }

  /** The three are silent while she types; what one of them was saying is said anew after her answer. */
  isTyping(on) {
    if (on) this.turns.reset();
    if (this.call.svaram.here) this.call.tell({ t: "types", on });
  }

  /** "And then?" in the talk: the evening is over. */
  end() {
    this.silence();
    return this.send("enough", {}, { wish: "ended" });
  }
}
