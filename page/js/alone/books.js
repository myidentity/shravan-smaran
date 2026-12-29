// Which book is open on this page, and her place in every other one: `server/MESSAGES.md`, "The books". A book is called by its `id`; the first one, whose words the page has itself, is
// called null here.

const NEW = { line: null, furthest: null, rows: [], goesOn: null, anew: null }; // of a book of which this page knows nothing yet

/** What `say` gives for another book than the first, by the name that the page's own words have for the same: out of its night (`night.js`), and all but the last from the shelf, where she has
 * just pressed it. */
const ITS_WORDS = { book: "name", writer: "writer", about: "says", part: "called" };

export class Books {
  /** `reader`: the model (`model.js`), which holds her place in the book that is open. */
  constructor(reader) {
    this.reader = reader;
    this.open = null;
    this.first = null; // the `id` of the first one, as soon as anybody has said it
    this.all = []; // `reader.books`: how far she is in each that is here, in one word
    this.put = new Map(); // her place in those that are not open, as this page knows it
  }

  named = (id) => (id && id !== this.first ? id : null);

  /** What a press carries that leads into the open book. */
  get beside() {
    return this.open ? { book: this.open } : {};
  }

  /** This one is open from now on, and her place in the other is put by. Nothing of it begins. Says whether it is another one than before. */
  turnTo(id) {
    const book = this.named(id), { line, furthest, rows, goesOn, anew } = this.reader;
    if (book === this.open) return false;
    this.put.set(this.open, { line, furthest, rows, goesOn, anew });
    this.open = book;
    Object.assign(this.reader, { ...NEW, ...this.put.get(book), ahead: null, last: null, listened: null, opening: null, pageFrom: null, reachedNow: null, sounding: null, told: null });
    this.put.delete(book);
    return true;
  }

  /** What the server says of the books. Of another than the open one it knows better how things stand, and this page takes it when she opens that. */
  take({ books = [], you, rows, goesOn }) {
    this.all = books;
    this.first = books[0]?.id ?? this.first;
    if (you && this.named(you.book) !== this.open) this.put.set(this.named(you.book), { line: you.line, furthest: you.furthest, rows, goesOn, anew: null });
  }

  /** She is somewhere in the open book, and only the server knows where: nothing is read before it has said it. */
  get isPlaceAwaited() {
    const { you, line } = this.reader;
    return Boolean(you) && line === null && this.all.find(({ id }) => this.named(id) === this.open)?.stage !== "not_begun";
  }

  /** Whether the open one can be read here, by what the server last said. */
  get isHere() {
    return !this.open || this.all.some(({ id }) => id === this.open);
  }

  /** The one that she has open on this page is not here any more: the first screen of the one that the server has open for her. */
  goBackTo(id) {
    this.reader.quiet();
    Object.assign(this.reader, { place: "door", question: null });
    this.turnTo(id);
  }

  /** How far she is in a book, by what the server last said, or null: she is nobody yet, or it is not here. */
  stageOf = (id) => this.all.find((book) => book.id === id)?.stage ?? null;

  /** What is known of the open one: its night, or its place on the shelf in the language of the page. */
  get known() {
    return this.reader.night ?? this.reader.shelf.told?.books.find(({ id }) => id === this.open) ?? null;
  }

  /** Where the open one comes from, as its row of the shelf says it: {short, says}. Null for the first one, and for any whose row says nothing of it. */
  get comesFrom() {
    return (this.open && this.known?.comes_from) || null;
  }

  /** On her first screen nothing true can be said of the open book yet: its lines have not come, or only the server knows where she is in it. */
  get isOpening() {
    const { you, night } = this.reader;
    return this.isPlaceAwaited || !(you ? night : !this.open || this.known);
  }

  /** She has gone from one book to another on this page. */
  get hasTurned() {
    return this.put.size > 0;
  }

  /** A word that the page has in its own words of the first book alone. Null for any other word, and while the first is open. `words`: the page's own (`words.js`). */
  word(key, words) {
    if (!this.open) return null;
    if (key === "label.cover") return words("alone.label.cover_of", { book: this.word("book"), writer: this.word("writer") });
    if (!(key in ITS_WORDS)) return null;
    return this.known?.[ITS_WORDS[key]] ?? "";
  }
}
