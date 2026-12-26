// The cards of one person, as this page holds them: which come today, which of them stands on the screen and with which side, what is read aloud, and the
// presses that the server has not heard of yet. The same for whoever reads alone and for somebody of a club. What is said: `server/MESSAGES.md`, "The cards".

import { another } from "../shelf/covers.js";
import { CardSound } from "./sound.js";

const FROM = ["door", "ended", "text"]; // where the server takes a press on a card
const PATIENT = 1000; // milliseconds that the screen she comes from stands there while the cards are fetched
const AGAIN = 2000; // milliseconds until the server is asked once more
const QUIET = 4000; // milliseconds in which she tries to remember, when both sides are read to her
const NOT_FINISHED = { finished: false, next: null, aloud: true, day: null, cards: [] }; // what the server says of whoever has not come to the last line
const HANGING = 3; // pictures in the tree when all is done

/** Whether the server still has the card of this press for today. "Not today" is of all of them. */
const holds = ({ cards }, { card }) => (card === null ? cards.length > 0 : cards.some(({ number }) => number === card));
const isNew = (card) => card.from === "night" && card.new;

/** Of which night a card is: Night One is number 1 in every book, so the book stands beside it, by its `id`, or null for the first one. */
const nightOf = (card) => ({ book: another(card.book), night: card.night });
const isOf = (card, { book, night }) => card.night === night && another(card.book) === book;

/** Which of the cards of today stand together under one sentence, the first ones first: the new ones of ONE night, on the day they were given or where nothing else is there; else all
 * that came back. Gives that night with its book, or null. */
function togetherWith([first, ...more]) {
  return isNew(first) && (first.given || more.every(isNew)) ? nightOf(first) : null;
}

export class Cards {
  /** `line`: the line to the server; `ask(t, more)`: a press, answered with {answer, why}; `place()`: where this page is; `there()`: where the server has
   * her; `comeBack()`: this page is hers again, if a newer one had replaced it; `nobody()`: the server knows nobody here yet, so there is nothing to ask;
   * `night()`: the number of the night that she has open, and `book()` the `id` of its book, null for the first one, which a club reads; `nameOf(id)`: what a book is called that is not the
   * open one, or null. */
  constructor({ line, ask, place, there, comeBack, draw, nobody = () => false, night = () => 1, book = () => null, nameOf = () => null }) {
    Object.assign(this, { line, ask, place, there, comeBack, draw, nobody, night, book, nameOf });
    this.any = { has: false, today: false }; // what the server says without being asked
    this.hasShelf = false; // whether the shelf of books has a place at the foot: at "/" (foot.js)
    this.clubLight = false; // and at "/", that somebody of her club has written: the light stands beside that of the cards (foot.js)
    this.untold = []; // {t, card, drawing, book, day}: presses, until the server has answered
    this.standing = null; // the one of them that found no line: its card stays on the screen until the server has it
    this.sound = new CardSound({ heard: () => this.draw(), over: () => this.sideIsOver(), failed: () => this.unheard() });
    this.close();
  }

  // Coming and going

  /** She wants to see them. What stands on the screen stays there until they have come, but not for long. */
  open() {
    this.close();
    this.wish = "all";
    if (this.nobody()) return void (Object.assign(this, { told: NOT_FINISHED, isOpen: true }), this.draw());
    this.comeBack();
    this.await(() => (this.isOpen = true));
  }

  /** The last line is over. If there are new cards of this night, they come by themselves: `await` asks for them, once the server knows of the last line. */
  expect() {
    this.close();
    Object.assign(this, { wish: "night", isAwaited: true });
  }

  await(then = () => {}) {
    this.isAwaited = true;
    this.fetch(true);
    this.timer = setTimeout(() => {
      this.isAwaited = false;
      then();
      this.draw();
    }, PATIENT);
  }

  /** Back to where she came from. What she has pressed is told to the server all the same. */
  close() {
    this.hush();
    clearTimeout(this.timer);
    Object.assign(this, { wish: null, isAwaited: false, isOpen: false, asked: false, told: null, rests: false });
    Object.assign(this, { number: null, turned: false, of: null, many: 0, pictures: [], gone: new Set() }); // `of`: the night whose new ones stand together now, or null
  }

  /** Any press while the night's cards were expected: whatever comes now comes too late. True if the screen it was meant for is over already. */
  isTooLate() {
    if (this.wish !== "night" || this.isOpen) return false;
    const { isAwaited } = this;
    this.close();
    return isAwaited;
  }

  tryAgain() {
    this.line.check();
    this.await();
    this.draw();
  }

  // From the server

  /** What stands in every `state` and `reader`. */
  hear(any) {
    this.any = any ?? this.any;
    if (!FROM.includes(this.place()) && this.wish) this.close();
    this.follow();
  }

  take(message) {
    if (this.standing && !holds(message, this.standing)) this.goOn(this.standing);
    if (!this.wish) return;
    const before = this.card?.number;
    this.told = message;
    this.gone = new Set(this.untold.filter((press) => press !== this.standing).map(({ card }) => card)); // the rest is in the message already
    const tonight = { book: this.book(), night: this.night() };
    const hasTonights = this.place() !== "door" && this.left.some((card) => isNew(card) && card.given && isOf(card, tonight));
    if (!this.isOpen && this.wish === "night" && !hasTonights) return void (this.close(), this.draw());
    if (!this.isOpen && hasTonights) this.seat(tonight); // at the end of a night its own come alone: the others wait behind the tab
    clearTimeout(this.timer);
    Object.assign(this, { isOpen: true, isAwaited: false });
    if (this.card?.number !== before) {
      this.hush();
      Object.assign(this, { number: null, turned: false });
    }
    this.sit();
    this.draw();
  }

  /** The first ones of the day, and the next ones when none of those that stood together is left. */
  sit() {
    if (this.left.length === 0) this.many = 0;
    else if (this.many === 0 || this.here.length === 0) this.seat(togetherWith(this.left));
  }

  /** `of`: see `togetherWith`. The pictures of those that stood there before them stay in the tree. */
  seat(of) {
    Object.assign(this, { of, rests: false, pictures: this.many === 0 ? [] : this.pictures });
    this.many = this.here.length;
  }

  /** The line is new: the server tells this page nothing of cards before it is asked. */
  connected() {
    this.asked = false;
    this.follow();
  }

  follow() {
    this.tell();
    this.fetch();
  }

  /** `sure`: the press that brings the server to where cards are told is on its way. */
  async fetch(sure = false) {
    if (!this.wish || this.asked || !this.line.greeted || !(sure || FROM.includes(this.there()))) return;
    const turn = (this.asked = {});
    const { answer } = await this.ask("cards");
    if (answer || this.asked !== turn) return;
    this.asked = false;
    this.later();
  }

  later() {
    clearTimeout(this.next);
    this.next = setTimeout(() => this.follow(), AGAIN);
  }

  // Reading the model

  /** Those of today that she has not pressed. */
  get left() {
    return this.told?.cards.filter(({ number }) => !this.gone.has(number)) ?? [];
  }

  /** Of these the ones that stand together now, under one sentence. */
  get here() {
    return this.evening ? this.left.filter((card) => isNew(card) && isOf(card, this.of)) : this.left;
  }

  /** They are the new ones of a night, and not some that came back. */
  get evening() {
    return this.of !== null;
  }

  /** The one on the screen, or null. */
  get card() {
    return this.here.find(({ number }) => number === this.number) ?? this.here[0] ?? null;
  }

  /** This one and those behind it. */
  get coming() {
    return this.here.slice(this.here.indexOf(this.card));
  }

  /** None of today comes after this one, here or behind the tab. */
  get isLast() {
    return this.coming.length === 1 && this.left.length === this.here.length;
  }

  /** The first of those that stand together: none of them has been pressed yet, and none stood before it. */
  get isFirst() {
    return this.here.length === this.many && this.card === this.here[0];
  }

  /** A press on this card is still on its way, and there is no line. */
  get isSearching() {
    return this.untold.length > 0 && !this.line.greeted;
  }

  /** Where one side can be heard, or null. The day's reading aloud is used up for what she asked, never for a card of the night. */
  address(card, side) {
    return card.from === "own" && !this.told.aloud ? null : (card.sounds?.[side] ?? null);
  }

  /** The cards from this one on that can be read one after the other, both sides of each. */
  get aloud() {
    const whole = (card) => this.address(card, "front") && this.address(card, "back");
    return whole(this.card) ? this.coming.filter(whole) : [];
  }

  // What she presses

  turn(over) {
    this.hush();
    this.turned = over;
    this.draw();
  }

  /** "I forgot", "I remembered", "Not today". The next card comes at once; without a line this one stands until the server has heard of it. A press says on which day its
   * card was shown: one that arrives on another day counts for nothing. */
  press(t) {
    this.hush();
    const { number, drawing, book } = t === "not_today" ? { number: null } : this.card;
    const press = { t, card: number, drawing, book, day: this.told.day };
    this.untold = [...this.untold.filter((one) => one !== this.standing), press]; // she may think better of it while it stands there
    if (this.line.greeted) this.goOn(press);
    else this.standing = press;
    this.tell();
    this.draw();
  }

  goOn({ card, drawing, book }) {
    this.standing = null;
    const at = this.here.findIndex(({ number }) => number === card);
    const after = this.here[at + 1] ?? null;
    if (card === null) this.rests = true;
    else if (at < 0) return;
    else {
      this.gone = new Set([...this.gone, card]);
      this.pictures = [...this.pictures, { drawing, book }].slice(-HANGING);
    }
    Object.assign(this, { number: after?.number ?? null, turned: false });
    if (this.here.length > 0 && !this.rests) return;
    this.any = { ...this.any, today: !this.rests && this.left.length > 0 };
    if (this.evening && this.place() !== "door") this.close(); // there the end of the night stands still
    else if (!this.rests) this.sit();
  }

  /** Tells the server, one press after the other. One that finds no line, or no answer, is told again: a second time it counts for nothing. */
  async tell() {
    if (this.telling) return;
    this.telling = true;
    while (this.untold.length > 0 && this.line.greeted && FROM.includes(this.there())) {
      const [press] = this.untold;
      const { answer, why } = await this.ask(press.t, press.card === null ? { day: press.day } : { card: press.card, day: press.day });
      if (!answer && why === null) continue; // as soon as there is a line
      this.untold = this.untold.filter((one) => one !== press && one.card !== press.card);
      if (this.standing?.card === press.card) this.goOn(this.standing);
      if (!answer) this.asked = false; // what stands here is not what the server has
      this.fetch();
      this.draw();
    }
    this.telling = false;
  }

  // Reading aloud

  /** In the tap itself. A second press ends it. With more than one card on a front it goes on by itself: the front, a quiet while, the back, the next. */
  readAloud() {
    const goes = this.isReading;
    this.hush();
    if (!goes) {
      this.all = !this.turned && !this.evening && this.aloud.length > 1;
      this.say();
    }
    this.draw();
  }

  get isReading() {
    return this.sound.playing || this.quiet;
  }

  /** The side that is shown. */
  say() {
    const address = this.address(this.card, this.turned ? "back" : "front");
    if (address) this.sound.play(address);
    else this.unheard(); // it was used up meanwhile
  }

  sideIsOver() {
    const [, next] = this.aloud;
    if (this.all && !this.turned) {
      this.quiet = true;
      this.clock = setTimeout(() => this.sayOn({ quiet: false, turned: true }), QUIET);
    } else if (this.all && next) return this.sayOn({ number: next.number, turned: false });
    else this.all = false;
    this.draw();
  }

  sayOn(then) {
    Object.assign(this, then);
    this.say();
    this.draw();
  }

  unheard() {
    this.hush();
    this.noSound = true;
    this.draw();
  }

  /** Everything that is read aloud ends, with whatever she presses. */
  hush() {
    clearTimeout(this.clock);
    this.sound.stop();
    Object.assign(this, { all: false, quiet: false, noSound: false });
  }
}
