// The shelf of books, as this page holds it: the books, which of them stands in front, and what she has asked of it, typed or said. What is said to the server and
// what comes back: `server/MESSAGES.md`, "The shelf". Nothing of it is kept anywhere: it is over when she leaves the shelf.

import { Microphone } from "../mic.js";
import { Recording, wordsOf } from "./recording.js";

export const LETTERS = 300; // of what she asks
const PATIENT = 10000; // milliseconds from her press to the books: after that it took too long. So long, too, the shelf itself is waited for
const ANSWERED = ["found", "nothing", "enough"]; // then her words have done what they were for

export class Shelf {
  /** `line`: the line to the server; `ask(t, more)`: a press, answered with {answer, why}; `language()`: the one she reads in; `comeBack()`: this page is hers again, if a
   * newer one had replaced it. */
  constructor({ line, ask, language, comeBack, draw }) {
    Object.assign(this, { line, ask, language, comeBack, draw });
    this.held = new Map(); // language: what the server said of the shelf, or null while it is on its way
    this.isUsedUp = false; // all the asking of today
    this.mic = new Microphone(() => this.micChanged());
    this.close();
  }

  // Coming and going

  open() {
    Object.assign(this, { isOpen: true, missed: false });
    this.fetch();
    this.draw();
  }

  close() {
    this.end();
    // `phase`: "whole", "hears", "looks", or what came of it: "found", "nothing", "late", "enough", "refused" (her microphone), "unheard". `words`: what stands in the
    // field. `one`: the book of the small sheet. `found`: [{book, why}]; `near`: the book that is named over them, or null. `tops`: how far she has moved the shelf, and what was found (`page.js`)
    Object.assign(this, { isOpen: false, missed: false, phase: "whole", words: "", one: null, found: [], near: null, tops: { whole: 0, found: 0 }, wantsField: false });
  }

  /** Once for each language, when she first opens it, and again where it did not come. */
  async fetch() {
    const code = this.language();
    if (this.held.has(code)) return;
    this.held.set(code, null);
    const patience = new AbortController(), clock = setTimeout(() => patience.abort(), PATIENT);
    try {
      const answer = await fetch(`/shelf/${code}.json`, { signal: patience.signal });
      if (!answer.ok) throw new Error("no shelf");
      this.held.set(code, await answer.json());
    } catch {
      this.held.delete(code);
      this.missed = true;
    }
    clearTimeout(clock);
    this.draw();
  }

  // Reading the model

  /** {books, examples, asks}, or null while it has not come. */
  get told() {
    return this.held.get(this.language()) ?? null;
  }

  get canBeAsked() {
    return this.told.asks && !this.isUsedUp;
  }

  bookOf(id) {
    return this.told.books.find((book) => book.id === id) ?? null;
  }

  /** What a book is called, in the language of the page. Null until the shelf has come, which is fetched for it where she has not opened it yet. */
  nameOf(id) {
    if (!this.missed) this.fetch();
    return this.told?.books.find((book) => book.id === id)?.name ?? null;
  }

  // Looking at it

  /** The small sheet of a book, or null: back to where she was. Whoever has gone to look at a book is not heard meanwhile. */
  show(id) {
    if (this.phase === "hears") this.toTheWhole();
    this.one = id === null ? null : this.bookOf(id);
    this.draw();
  }

  /** From whatever came of an asking, or from the middle of one. Words that had no answer stay in the field. `anew`: she wants to type now. */
  toTheWhole({ anew = false, words = ANSWERED.includes(this.phase) ? "" : this.words } = {}) {
    this.end();
    Object.assign(this, { phase: "whole", words, wantsField: anew });
    this.draw();
  }

  // Asking

  /** Whatever was under way is over: what still comes of it is for nobody, and her microphone is closed. */
  end() {
    this.q = null;
    this.mic.close();
    this.recording?.end();
    this.recording = null;
  }

  /** A step that something will come of. It is known by a number of its own. */
  begin(phase) {
    this.end();
    this.comeBack();
    [this.q] = crypto.getRandomValues(new Uint32Array(1));
    Object.assign(this, { phase, since: Date.now(), isTaken: false });
    return this.q;
  }

  /** What has come of it. She sees it from its top. */
  comes(phase, found = [], near = null) {
    this.end();
    Object.assign(this, { phase, found, near, tops: phase === "found" ? { ...this.tops, found: 0 } : { ...this.tops, whole: 0 } });
    if (phase === "enough") this.isUsedUp = true;
    this.draw();
  }

  /** What she is in the mood for, in her words. Once, however often it is pressed. */
  say(words) {
    if (this.phase === "looks" || !words.trim()) return;
    this.begin("looks");
    this.send(words);
  }

  async send(words) {
    const { q } = this;
    this.words = words.trim().slice(0, LETTERS);
    this.draw();
    const { answer, why } = await this.ask("ask_shelf", { q, code: this.language(), text: this.words });
    if (q !== this.q) return;
    if (answer) this.isTaken = true;
    else this.refuse(why);
  }

  /** The server takes nothing, or nobody has said that it does. It is not asked again but by a press of hers. */
  refuse(why) {
    this.comes(why === "all" ? "enough" : "late");
  }

  /** `shelf_found`. Of the books it brings only those are shown that stand on this shelf; and `near`, the nearest that can be read where none of them can be, only if it is one that can. */
  take({ q, how, books, near }) {
    if (q !== this.q) return;
    const found = books.map(({ id, why }) => ({ book: this.bookOf(id), why })).filter(({ book }) => book);
    if (how === "over") this.comes("enough");
    else if (how === "failed") this.comes("late");
    else if (how === "none" || found.length === 0) this.comes("nothing");
    else this.comes("found", found, near && this.bookOf(near)?.nights ? this.bookOf(near) : null);
  }

  /** Looks at the clock, and whether there is a line: an answer to what an older one has taken comes to nobody. */
  look() {
    if (this.phase === "looks" && (Date.now() - this.since >= PATIENT || (this.isTaken && !this.line.greeted))) this.comes("late");
  }

  // Asking aloud

  /** In the tap itself: the phone opens the microphone at no other time. */
  async speak() {
    if (["hears", "looks"].includes(this.phase)) return;
    const q = this.begin("hears");
    this.mic.open("shelf");
    this.word = this.ask("hear_shelf", { code: this.language() });
    this.draw();
    const { answer, why } = await this.word;
    if (q === this.q && !answer) this.refuse(why);
  }

  micChanged() {
    const { state, track } = this.mic;
    if (state === "refused") return this.comes("refused");
    if (state === "off") return this.toTheWhole(); // the phone took it away
    if (state === "open") this.recording = new Recording(track, () => this.done());
    return this.draw();
  }

  /** She has said it, or the longest time is over. Her words come into the field, and are asked like typed ones. */
  async done() {
    const { q, recording, word } = this;
    const sound = recording.end();
    this.mic.close();
    Object.assign(this, { recording: null, phase: "looks", words: "", since: Date.now() });
    this.draw();
    const [whole, { answer }] = await Promise.all([sound, word]);
    if (q !== this.q || !answer) return;
    const words = await wordsOf(whole, answer.word);
    if (q !== this.q) return;
    if (words === null) this.comes("late");
    else if (words.trim()) this.send(words);
    else this.comes("unheard");
  }
}
