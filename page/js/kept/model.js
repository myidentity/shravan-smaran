// "What I kept from it": the cards of a night as the book has them, which of them stand on the picture and under which name, and the picture itself, a file that this phone makes. The
// server tells the cards and her own name (`night_cards`, server/MESSAGES.md, "What she kept") and is told nothing of what becomes of them.

import { makePicture } from "./file.js";
import { nightName } from "../night.js";
import { FILE, copy, keep, send, wayOfThisPhone } from "./sheet.js";

export const MOST = 3; // cards on the picture
export const LETTERS = 40; // of the name on it
const AGAIN = 2000; // milliseconds until the server is asked once more
const STILL_READ = 40000; // milliseconds in which a phone that saves the picture may still be reading it

/** So many letters of a name, each sign counted as one. */
export const cutName = (name) => [...name].slice(0, LETTERS).join("");

export class Share {
  /** `line`: the page's line to the server; `ask(t, more)`: a press, answered with {answer, why}; `kept`: what this phone holds at "/", where `chosen` and `signed` are hers;
   * `finished()`: the numbers of the nights that she has finished of the book that is open, and `book()`: the `id` of that book, null for the first one. */
  constructor({ line, ask, kept, draw, finished, book = () => null }) {
    Object.assign(this, { line, ask, kept, draw, finished, openBook: book });
    this.say = null;
    this.close();
  }

  /** The words, the app's name and the language of the page, given anew at each drawing: they stand on the picture. Once this phone does not know who she is any more, nothing of hers
   * stays on the screen. */
  speaks(say, app, language) {
    Object.assign(this, { say, app, language });
    if (this.opened && !this.isOpen) this.close();
  }

  // Coming and going

  /** Of the night with this number, of the open book. */
  open(night) {
    this.close();
    Object.assign(this, { night, book: this.openBook(), opened: true, way: wayOfThisPhone() });
    this.fetch();
    this.draw();
  }

  /** Back to the screen she came from. */
  close() {
    clearTimeout(this.next);
    this.giveBack();
    Object.assign(this, { opened: false, asked: null, told: null, isAway: false }); // `told`: the server's `night_cards`; `isAway`: it did not come
    Object.assign(this, { made: null, making: null, failed: null }); // {key, url, file}: the picture; {key}: what is being made; the key of one that cannot be made
    Object.assign(this, { way: "none", used: false, notice: null, isChanging: false, holdsWords: false }); // `used`: she has sent it, kept it or copied the words
  }

  get isOpen() {
    return this.opened && Boolean(this.kept.get("secret"));
  }

  /** Asks for the night's cards. Where they do not come she can press, and it is tried again by itself: the line may be back before she has. */
  async fetch() {
    clearTimeout(this.next);
    const turn = (this.asked = {});
    const { answer } = await this.ask("night_cards", { night: this.night, ...(this.book ? { book: this.book } : {}) });
    if (this.asked !== turn) return;
    if (answer?.cards?.length) {
      Object.assign(this, { told: answer, isAway: false });
      this.make();
    } else {
      this.isAway = true;
      this.next = setTimeout(() => this.fetch(), AGAIN);
    }
    this.draw();
  }

  askAgain() {
    this.isAway = false;
    this.line.check();
    this.fetch();
  }

  // What stands on it

  get cards() {
    return this.told?.cards ?? [];
  }

  /** The other nights of which she has something to show. */
  get others() {
    return this.finished().filter((number) => number !== this.night);
  }

  /** Under what her choice for this night is kept: its number for the first book, whose nights had these keys before there was another one; its book and its number for any other. */
  get place() {
    return this.book ? `${this.book}/${this.night}` : this.night;
  }

  /** What she chose, a list for each night by its `place`. A phone that holds one list alone has it from the time when there was only Night One. */
  get hers() {
    const held = this.kept.get("chosen");
    if (Array.isArray(held)) return { 1: held };
    return held && typeof held === "object" ? held : {};
  }

  /** The numbers of the cards on it, in the night's order: those she chose of this one, as far as the night has them, else its first three. */
  get chosen() {
    const all = this.cards.map(({ number }) => number), hers = this.hers[this.place] ?? [];
    const there = all.filter((number) => hers.includes(number));
    return (there.length ? there : all).slice(0, MOST);
  }

  get name() {
    return cutName(String(this.kept.get("signed") ?? this.told?.name ?? "").trim());
  }

  get picked() {
    return this.cards.filter(({ number }) => this.chosen.includes(number));
  }

  /** All that is painted (`picture.js`). A question of hers, a letter, a club: nothing here knows of any. */
  get what() {
    const { say, app, language, name, book } = this;
    const words = { head: say.kept("title"), under: say.kept("from", { book: say("book"), night: nightName(say, this.night) }), app: app.split(" ") };
    return { cards: this.picked.map(({ title, quote }) => ({ title, quote })), name, language, words, book };
  }

  /** The words that go with it. The address is that of the app alone: what else stands in the page's may be a key. */
  get text() {
    const { say } = this;
    return `${say.kept("sentence", { book: say("book"), night: nightName(say, this.night) })}\n${location.origin}`;
  }

  choose(number) {
    const { chosen } = this, isOn = chosen.includes(number);
    if (isOn && chosen.length === 1) return void (this.notice = "one_stays");
    if (!isOn && chosen.length === MOST) return void (this.notice = "three_fit");
    this.kept.set("chosen", { ...this.hers, [this.place]: isOn ? chosen.filter((one) => one !== number) : [...chosen, number] });
  }

  /** Emptied it stays empty: that is another thing than a name never touched. */
  sign(name) {
    this.kept.set("signed", cutName(name).trim());
  }

  // The file

  /** The picture that stands there and is sent: only the one of what is chosen now. */
  get picture() {
    return this.told && this.made?.key === JSON.stringify(this.what) ? this.made : null;
  }

  /** Nothing comes: this phone cannot make it. Its words can be sent all the same. */
  get hasFailed() {
    return this.failed !== null && this.failed === this.making?.key;
  }

  /** Makes it of what is chosen now. Only the last one counts; one in the phone's own letters is made anew as soon as those of the page have come. */
  async make() {
    const { what } = this, key = JSON.stringify(what);
    if (this.making?.key === key) return;
    const turn = (this.making = { key });
    try {
      for (let later = true; later; ) {
        const made = await makePicture(what);
        if (this.making !== turn) return;
        this.put(key, made.blob);
        later = await made.later;
        if (this.making !== turn) return;
      }
    } catch {
      if (this.making !== turn) return;
      this.failed = key;
      this.draw();
    }
  }

  put(key, blob) {
    this.giveBack();
    this.made = { key, url: URL.createObjectURL(blob), file: new File([blob], FILE, { type: "image/png" }) };
    this.draw();
  }

  /** The address of a picture that is over. */
  giveBack() {
    const { url } = this.made ?? {};
    if (url) setTimeout(() => URL.revokeObjectURL(url), STILL_READ);
  }

  // Sending it. Each in the tap itself

  get can() {
    return this.way === "file" && this.hasFailed ? "words" : this.way;
  }

  async send() {
    const { can, picture } = this;
    const how = await send(this.text, can === "file" ? picture.file : null);
    if (how === "sent") this.used = true;
    if (how === "refused") this.way = can === "file" ? "words" : "none"; // the next press does what is left
    this.draw();
  }

  keep() {
    keep(this.picture.url);
    Object.assign(this, { used: true, notice: "is_it_not_there" });
  }

  async copy() {
    const isCopied = await copy(this.text);
    Object.assign(this, isCopied ? { used: true, notice: "copied" } : { holdsWords: true });
    this.draw();
  }

  /** "Done": back to the picture, as it is now. */
  done() {
    this.isChanging = false;
    this.make();
  }
}
