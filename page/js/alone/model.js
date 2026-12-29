// The one model of the page of whoever reads alone: where she is, which line, her question. What she presses happens here at
// once, with a line to the server or without one; the server is told, and brought along when it did not hear.

import { Hour } from "../back/hour.js";
import { Cards } from "../cards/model.js";
import { forgetHer, leaveHerClub } from "../keep.js";
import { Share } from "../kept/model.js";
import { inOrder, offered } from "../languages.js";
import { Nights } from "../night.js";
import { Shelf } from "../shelf/model.js";
import { Book } from "../sound.js";
import { Books } from "./books.js";
import { Line } from "./line.js";
import { look, nextPress, withView } from "./numbers.js";
import { cut, onThePage } from "./on_page.js";
import { NO, field, no, sending, taken, written } from "./question.js";
import { Said } from "./said.js";
import { Talk } from "./talk.js";
import { Turning } from "./turning.js";

const NIGHT_ONE = { number: 1 }; // what is open while the server has said nothing of the nights
const TROUBLE_STAYS = 8000;
const AGAIN = 2000; // milliseconds until the server is told once more what it did not take
const TRIES = 5;

export class Reader {
  constructor({ address, page, kept, language, draw }) {
    Object.assign(this, { kept, draw, language });
    this.languages = offered();
    this.you = null; // what the server last said of her
    this.books = new Books(this); // which one is open. `rows`, `line`, `furthest` and `anew` below are of that one
    this.fromClub = false; // a press in her club has led here
    this.club = null; // what her club is called, as this phone knows it (`../keep.js`): the server says nothing of one here
    this.rows = []; // what the server last said of the nights that she may open, each with the language in which it said it (`reader.nights`)
    this.goesOn = null; // whether the open book has more than its nights that are here, once the server has said it
    this.over = null; // what is used up today
    this.place = "door"; // where she is, as this page shows it
    this.way = null; // "ear" or "eye"
    this.line = null; // her place in the book
    this.sounding = null; // the line that the server has been told is heard
    this.furthest = null;
    this.reachedNow = null; // the number of the night whose end she has come to for the first time since she opened the book here
    this.ahead = null; // {first, last}: the screen she is only looking ahead at
    this.opening = null; // the line at which the text is to open
    this.pageFrom = null; // the number of the first night that stands on the page of the text, where it is another than the one she has open: she has read on out of it (on_page.js)
    this.last = null; // the last line that stood whole on her screen when it rested, by eye; 0 while it has not rested yet
    this.listened = null; // the line where the listening stopped, for whoever then reads herself
    this.question = null; // see question.js
    this.notice = null; // a sentence that stands until her next press
    this.trouble = false; // a press did not work
    this.held = false; // the phone does not let the book be heard
    this.replaced = false; // a newer page is hers
    this.anew = null; // whether she has begun a night again that she has finished, as this page knows it before the server says so
    this.waiting = 0; // presses that have no answer yet
    this.told = null; // the last screen the server has heard of
    this.aside = null; // what stands over the screen for as long as she looks at it (`screens/aside.js`): {what: "comes_from"} or {what: "milestones"}, or {what: "piece", address}
    this.untold = []; // what she has seen while there was no line
    this.nights = new Nights(() => this.follow());
    this.book = new Book({ moved: () => this.moved(), ended: () => this.ended(), heldBack: (yes) => this.change({ held: yes }) });
    this.book.audio.addEventListener("pause", () => this.silenced());
    this.turning = new Turning(this); // from one night into the next, by ear
    this.said = new Said(() => this.complain(), () => this.draw());
    this.talk = new Talk(this);
    this.server = new Line({ address, hello: () => this.hello(page), hear: (message) => this.take(message) });
    this.cards = new Cards({
      line: this.server, ask: (t, more) => this.server.ask(t, more), place: () => this.place, there: () => this.you?.place,
      comeBack: () => this.replaced && this.comeBack(), draw: () => this.draw(), nobody: () => !this.you && !this.kept.get("secret"),
      night: () => this.open.number, book: () => this.books.open, nameOf: (id) => this.shelf.nameOf(id),
    });
    this.cards.hasShelf = true;
    this.shelf = new Shelf({
      line: this.server, ask: (t, more) => this.server.ask(t, more), language: () => this.language, comeBack: () => this.replaced && this.comeBack(), draw: () => this.draw(),
    });
    this.hour = new Hour(kept);
    this.share = new Share({
      line: this.server, ask: (t, more) => this.server.ask(t, more), kept, draw: () => this.draw(), book: () => this.books.open,
      finished: () => this.rows.filter((row) => this.stageOf(row) === "finished").map(({ number }) => number),
    });
  }

  hello(page) {
    const secret = this.kept.get("secret");
    return { alone: true, page, ...(secret ? { secret } : {}), ...(this.fromClub ? { from_club: true } : {}) };
  }

  // Reading the model

  /** What the server last said of her, if it was of the book that is open here: her two numbers there are of one book. */
  get here() {
    return this.you && this.books.named(this.you.book) === this.books.open ? this.you : null;
  }

  /** The row of the night that she has open: the one in which her place stands. */
  get open() {
    return this.rowOf(this.line);
  }

  /** The row of the night in which this line stands. */
  rowOf(line) {
    return this.rows.filter(({ first }) => line >= first).at(-1) ?? this.rows[0] ?? NIGHT_ONE;
  }

  /** The night after the one she has open, where she stands at the last line of that one: "And then?" from the shelf leads into it. Else null. */
  get after() {
    const next = this.rows[this.rows.indexOf(this.open) + 1];
    return next && this.line >= next.first - 1 ? next : null;
  }

  /** Its lines and its sound. Any other night is fetched only when she opens it, and none while only the server knows which book she had open. */
  get night() {
    if (this.isAwaited) return null;
    return this.nights.get(this.language, this.open.number, this.books.open);
  }

  /** Its lines have not come for a while: there is nothing to read, and the screen says why. */
  get isLate() {
    return this.nights.isLate(this.language, this.open.number, this.books.open);
  }

  /** The furthest line she has come to in the whole of the open book: by what the server last said, or by this page, whichever is further. */
  get reached() {
    return Math.max(this.here?.furthest ?? 0, this.furthest ?? 0);
  }

  /** How far she is in a night: "not_begun", "inside" or "finished". By its last line where this page knows it, else by what the server last said. */
  stageOf({ number, first, stage }) {
    const last = this.nights.known(this.language, number, this.books.open)?.last;
    if (last ? this.reached >= last : stage === "finished") return "finished";
    if (this.reached < first) return "not_begun";
    return "inside";
  }

  /** The newest night that she has finished, or null. */
  get finishedLast() {
    return this.rows.filter((row) => this.stageOf(row) === "finished").at(-1) ?? null;
  }

  /** She has finished everything of the open book that is here: "goes_on", or "over" where the book ends with it. Null where something of it waits for her, and while the server has not said it: just
   * after the last line nobody knows yet whether a later night is here. */
  get rests() {
    if (this.goesOn === null || this.rows.at(-1)?.stage !== "finished") return null;
    return this.goesOn ? "goes_on" : "over";
  }

  /** The same at the end of the night she has open, or "waits" where another one comes after it here. */
  get follows() {
    return this.rows.indexOf(this.open) < this.rows.length - 1 ? "waits" : this.rests;
  }

  /** This browser has been here, and the server has not said yet where she was. */
  get isAwaited() {
    return !this.you && !this.replaced && this.place === "door" && Boolean(this.kept.get("secret")) && !this.server.greeted;
  }

  /** By eye: the last line of all that stands on the page is on her screen, or she has scrolled past it. */
  get isAtTheLastLine() {
    const end = onThePage(this).at(-1)?.night;
    return Boolean(end) && this.last === end.last;
  }

  /** And it has counted: who only looks ahead has not finished the night, here as on the server. */
  get isAtTheEnd() {
    return this.isAtTheLastLine && this.furthest >= this.last;
  }

  /** After the last line, by ear: also while she asks from there. Nothing comes after it but the end itself. */
  get isAfterTheLastLine() {
    return this.place === "ended" || (this.place === "asking" && this.way === "ear" && this.talk.from === "ended");
  }

  /** She has come to some line of the book. */
  get hasBegun() {
    return Boolean(this.here && this.night) && this.reached >= this.rows[0].first;
  }

  /** She is in the night she has open for the first time: there is something to go on from. */
  get isUnderWay() {
    return Boolean(this.here && this.night) && this.stageOf(this.open) === "inside";
  }

  /** She has come to the last line of the night she has open, once and for all. */
  get hasFinished() {
    return Boolean(this.here && this.night) && this.stageOf(this.open) === "finished";
  }

  /** She has finished the night she has open, has begun it anew, and has not come to its end again: there is a place to go on from. */
  get isInside() {
    return this.hasFinished && (this.anew ?? !this.you.finished);
  }

  change(some) {
    Object.assign(this, some);
    this.draw();
  }

  /** A press did not work: the sentence stands for a while. */
  complain() {
    clearTimeout(this.calm);
    this.calm = setTimeout(() => this.change({ trouble: false }), TROUBLE_STAYS);
    this.change({ trouble: true });
  }

  // From the server

  take(message) {
    if (message.t === "who") this.kept.set("secret", message.secret);
    else if (message.t === "reader") this.takeReader(message);
    else if (message.t === "written") this.takeWritten(message);
    else if (message.t === "cards") this.cards.take(message);
    else if (message.t === "club_light") this.lightClub(message.on);
    else if (message.t === "left") (leaveHerClub(), this.draw()); // she was taken out of her club: the book goes on, and only "Club" leads elsewhere
    else if (message.t === "shelf_found") this.shelf.take(message);
    else if (message.t === "replaced") this.giveUp();
  }

  /** Somebody of her club has written, or she has had its page since. */
  lightClub(on) {
    this.cards.clubLight = Boolean(on);
    this.draw();
  }

  takeReader({ languages, you, books, nights = [], goes_on: goesOn = null, over, cards, club_light: isLit }) {
    const first = !this.server.greeted, rows = nights.map((row) => ({ ...row, language: you?.language }));
    Object.assign(this, { languages: inOrder(languages), you, over, fromClub: false });
    this.books.take({ books, you, rows, goesOn });
    if (first && this.server.fresh && you && this.place === "door" && this.waiting === 0) this.books.turnTo(you.book); // what she had open last, unless a press of hers is just opening another
    if (you && !this.books.isHere) this.books.goBackTo(you.book);
    if (this.here || !you) Object.assign(this, { rows, goesOn });
    if (first && this.server.fresh && this.here) this.adopt(you);
    else if (this.here && this.furthest === null) this.stand(you); // opened here, and only now said
    if (first && !you && this.kept.get("secret")) forgetHer(this.kept); // the server knows nobody by it any more
    if (this.here && this.anew === !you.finished) this.anew = null; // it knows it too now
    if (first) setTimeout(() => this.catchUp()); // after this hello is over
    else if (this.waiting === 0 && !this.bringing) this.compare();
    this.cards.clubLight = Boolean(isLit);
    this.cards.hear(cards);
    this.follow();
  }

  /** Her place in a book that this page has opened without knowing it. Straight from the shelf she does not hear the last line of a night once more: see `after`. */
  stand({ line, furthest }) {
    Object.assign(this, { line, furthest });
    if (this.place !== "door" && this.after) this.turnTo(this.after);
  }

  /** What the server keeps for her, on a page that has just been opened, or is hers again. */
  adopt({ language, way, line, furthest }) {
    Object.assign(this, { language, line, furthest, anew: null, way: this.place === "door" ? way ?? "ear" : this.way }); // who has only heard it with a club has used no way here
    if (this.place === "reading") this.read(line);
    if (this.place === "text") Object.assign(this, { opening: line, pageFrom: null });
  }

  /** The server has said something by itself. */
  compare() {
    const { you, place } = this;
    if (!you) return;
    if (this.here && this.untold.length === 0 && place !== "reading") this.furthest = you.furthest;
    if (place === "asking" && (you.place !== "asking" || this.over)) this.talk.ended(NO[this.over]);
    else if (place !== "asking" && you.place === "asking") this.bring(); // a call that came too late
  }

  /** What the server could not hear while there was no line. */
  async catchUp() {
    this.cards.connected();
    if (this.place === "asking" && this.you?.place !== "asking" && this.waiting === 0) this.talk.ended();
    await this.bring();
    if (["sending", "thinking"].includes(this.question?.phase) && this.question.how === "typed") this.send();
  }

  /** Brings the server to where this page is. */
  async bring() {
    if (this.bringing || this.waiting > 0) return;
    this.bringing = true;
    for (let tries = 0; tries < TRIES && this.server.greeted && !this.replaced; tries++) {
      this.recount();
      const { first: id, open } = this.books;
      const there = this.you && { ...this.you, night: this.here ? this.rows.filter(({ first }) => this.you.line >= first).at(-1)?.number : null };
      const next = nextPress({ place: this.place, way: this.way, line: this.line, code: this.language, night: this.open.number, book: open ?? (this.you ? this.you.book && id : undefined) }, there);
      if (!next) break;
      const { why } = await this.server.ask(...next);
      if (why) await new Promise((resolve) => setTimeout(resolve, AGAIN));
    }
    this.bringing = false;
  }

  /** Tells how far she has come meanwhile, in the way that counts where the server has her. */
  recount() {
    if (this.here?.place === "reading" && this.line !== null) this.server.tell("at", { line: this.line });
    if (this.here?.place !== "text") return;
    const open = this.rowOf(this.here.line); // it takes the lines of no other night: what she has seen of a later one waits until it has that one open
    this.untold = this.untold.filter(({ first, last }) => this.rowOf(first) !== open || !this.server.tell("view", { first, last }));
  }

  /** A newer page of hers has taken over: this one falls silent and does not come back by itself. */
  giveUp() {
    this.server.close();
    this.quiet();
    this.change({ replaced: true, place: "door", question: null });
  }

  /** Tells the server of a press. The page does not wait for it. Gives why it was refused, or null. */
  async tell(t, more = {}) {
    this.waiting++;
    if (this.replaced) this.comeBack();
    this.draw();
    const { answer, why } = await this.server.ask(t, more);
    this.waiting--;
    if (!answer && (why === null || why === "here")) this.bring();
    else if (this.untold.length > 0) this.recount(); // what she has seen while this press waited for a line
    this.follow();
    return why;
  }

  /** From a page that a newer one had replaced: this one is hers again. */
  comeBack() {
    this.replaced = false;
    this.server.open({ fresh: true });
  }

  // Keeping in step

  follow() {
    this.book.use(this.night);
    if (this.night && this.line === null && this.place !== "door" && !this.books.isPlaceAwaited) this.beginAt(this.night.first);
    if (this.place === "reading" && !this.book.playing && !this.book.finished) this.read(this.line);
    if (this.place === "text" && this.opening === null && this.last === null && this.line !== null && this.night) this.opening = this.line; // a text that was opened before anybody knew where
    this.talk.follow();
    this.turning.look();
    this.draw();
  }

  /** Nobody has begun before the first line is there: she stands at it, and has reached nothing. */
  beginAt(line) {
    Object.assign(this, { line, furthest: line - 1 });
  }

  /** Another night than the one she has open, at the line where it goes on, or at its first. Where she is on the screen stays the caller's. Inside one that is the furthest line she has come to, as on the
   * server; what that last said of it (`row.line`) may be older than what she has read since without a line. */
  turnTo(row, line = this.stageOf(row) === "inside" ? this.reached : row.first) {
    Object.assign(this, { line, anew: null, ahead: null, last: null, listened: null, pageFrom: null });
  }

  /** The book is read from the beginning of a line, and on. In the tap itself where the phone asks for one. */
  read(line) {
    if (!this.night || this.books.isPlaceAwaited) return this.book.wake();
    this.line = line ?? this.night.first;
    Object.assign(this, { held: false, listened: null, sounding: null });
    this.book.use(this.night); // after a moment of quiet it holds none
    this.book.play(this.line);
  }

  /** Everything that sounds or hears, stops. */
  quiet() {
    this.turning.stop();
    this.book.stop();
    this.said.stop();
    this.talk.close();
    this.cards.close();
    this.share.close();
    this.shelf.close();
  }

  moved() {
    const { book, night } = this;
    if (!book.playing) return;
    const line = Math.max(night.lineAt(book.second), this.line);
    if (line === this.sounding) return;
    this.sounding = line;
    this.comesTo(line);
    this.change({ line });
    this.server.tell("at", { line });
  }

  /** After the last line. The server counts the night as finished now, and says whether the next one is here: then that is heard in a moment (turning.js). */
  ended() {
    const line = this.night.last;
    this.anew = false;
    this.comesTo(line);
    this.turning.begin();
    this.change({ place: "ended", line });
    this.server.tell("at", { line });
    this.tell("ended");
  }

  /** The end itself stands there now; where cards come, it is not to be seen before them. */
  itsCardsCome() {
    this.cards.expect();
    this.cards.await(); // asked for after "ended", or the server has none yet
    this.draw();
  }

  /** The next night is heard, as if she had pressed "Go on to Milestone Two": where she stopped in it, or from its beginning where she has come to its end before. */
  hearsOn(row) {
    const isAgain = this.stageOf(row) === "finished";
    this.turnTo(row);
    Object.assign(this, { anew: isAgain || null, place: "reading", told: null });
    this.read(this.line);
    this.tell(isAgain ? "restart" : "go_on", { way: "ear", night: row.number });
  }

  /** The sound has stopped without a press of hers: a call came in, or the headphones went. */
  silenced() {
    const { audio, playing, moving } = this.book;
    if (this.place === "reading" && playing && moving && audio.paused && !audio.ended) this.pause();
  }

  pause() {
    this.book.stop();
    this.place = "paused";
    return this.tell("pause", { line: this.line });
  }

  /** How far she has come, which never goes back; and whether that is the end of the night she has open, for the first time. */
  comesTo(line) {
    const { last } = this.night;
    if (this.furthest < last && line >= last) this.reachedNow = this.open.number;
    this.furthest = Math.max(this.furthest, line);
  }

  // By eye

  /** What stands on her screen: still for a second, or at a press; or going by slowly (`moves`). That counts too, but which line ends her screen is not looked at then: with the last one another panel
   * comes, or goes, and that moves the text.
   *
   * Where a view that counts reaches into the next night, her place goes over with it: the end of the one she has open first, then the press that opens the next, then what stands there of that. */
  sees(view, moves = false) {
    if (!view || this.place !== "text" || !this.night) return;
    const { own, beyond, next } = cut(view, this), last = moves ? this.last ?? 0 : view.last;
    if (!own && !beyond) return void ((this.ahead || last !== this.last) && this.change({ ahead: null, last })); // she looks back at what stands above the night she has open
    const all = { first: (own ?? beyond).first, last: view.last };
    if (!beyond || look(this, all.first, all.last).ahead) return this.counts(all, last, beyond !== null);
    if (own) this.counts(own, last);
    this.goInto(next.row);
    this.counts(beyond, last);
  }

  /** What stands before her eyes of the night she has open. `isBeyond`: she is far ahead, in the next one, and the server takes no line of that. */
  counts(view, last, isBeyond = false) {
    const { line, furthest, ahead } = look(this, view.first, view.last);
    const told = `${view.first} ${view.last}`, from = this.furthest;
    const news = line !== this.line || furthest !== this.furthest || ahead !== Boolean(this.ahead) || last !== this.last;
    this.comesTo(furthest);
    Object.assign(this, { line, ahead: ahead ? view : null, last });
    if (!isBeyond && told !== this.told && !this.server.tell("view", view) && !ahead) this.untold = withView(this.untold, view, from, this.night.last);
    this.told = told;
    if (view.last === this.night.last && !ahead) this.anew = false;
    if (news) this.draw();
  }

  /** Her place goes over into the next night, which stands on the page already. That moves how far she has come by nothing. */
  goInto(row) {
    this.pageFrom ??= this.open.number;
    Object.assign(this, { line: row.first, anew: this.stageOf(row) === "finished" || null });
    this.tell("go_on", { way: "eye", night: row.number });
  }

  /** "I have read this far": also into the next night. */
  hasReadThisFar() {
    const { own, beyond, next } = cut(this.ahead, this);
    this.ahead = null;
    if (own) this.readTo(own);
    if (!beyond) return;
    this.goInto(next.row);
    this.readTo(beyond);
  }

  readTo({ first, last }) {
    this.comesTo(last);
    this.line = first;
    this.tell("read_far", { first, last });
  }

  // A question in writing

  /** Sends it, or sends it once more after a lost line: the same number is the same question. */
  async send() {
    const { q, text } = this.question;
    const { answer, why } = await this.server.ask("typed", { q, text });
    if (this.question?.q !== q) return;
    if (answer) this.change({ question: taken(this.question, Date.now()) });
    else if (why === "all") this.change({ question: no("over_all") });
    else if (why) this.change({ question: field(text, NO[why] ?? "did_not_work") });
  }

  write(question) {
    this.change({ question: sending(question, Date.now()) });
    this.send();
  }

  takeWritten(message) {
    if (this.question?.how !== "typed" || message.q !== this.question.q) return;
    this.change({ question: message.kind === "over" ? no("over_all") : written(this.question, message) });
  }
}
