// Which book is open on this page, and her place in every other one: `server/MESSAGES.md`, "The books". A book is called by its `id`; the first one, whose words the page has itself, is
// called null here.

const NEW = { line: null, furthest: null, rows: [], anew: null }; // of a book of which this page knows nothing yet

/** What `say` gives for another book than the first, by the name that the page's own words have for the same: out of its night (`night.js`). */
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
    const book = this.named(id), { line, furthest, rows, anew } = this.reader;
    if (book === this.open) return false;
    this.put.set(this.open, { line, furthest, rows, anew });
    this.open = book;
    Object.assign(this.reader, { ...NEW, ...this.put.get(book), ahead: null, last: null, listened: null, opening: null, sounding: null, told: null });
    this.put.delete(book);
    return true;
  }

  /** What the server says of the books. Of another than the open one it knows better how things stand, and this page takes it when she opens that. */
  take({ books = [], you, rows }) {
    this.all = books;
    this.first = books[0]?.id ?? this.first;
    if (you && this.named(you.book) !== this.open) this.put.set(this.named(you.book), { line: you.line, furthest: you.furthest, rows, anew: null });
  }

  /** She is somewhere in the open book, and only the server knows where: nothing is read before it has said it. */
  get isPlaceAwaited() {
    const { you, line } = this.reader;
    return Boolean(you) && line === null && this.all.find(({ id }) => this.named(id) === this.open)?.stage !== "not_begun";
  }

  /** A word that the page has in its own words of the first book alone. Null for any other word, and while the first is open. */
  word(key) {
    if (!this.open || !(key in ITS_WORDS)) return null;
    return this.reader.night?.[ITS_WORDS[key]] ?? "";
  }
}
