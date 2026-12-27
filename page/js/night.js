// The part of a night that is read: its lines, and the moment at which each begins in the sound.

export class Night {
  /** `name`, `writer`, `says`, `called`: of a book that is not the first; of that one the page has them in its own words. `comes_from`: of one that says where it comes from. */
  constructor({ first, last, seconds, sound, lines, starts, pictures, name, writer, says, called, comes_from }) {
    Object.assign(this, { first, last, seconds, sound, lines, starts, name, writer, says, called, comes_from });
    this.printed = Boolean(pictures?.printed); // its pictures are pieces of the printed page, and each can be opened
    this.plates = pictures?.plates ?? {}; // {line: address}: by eye each picture stands once, after this line
    this.moments = Object.entries(pictures?.by_ear ?? {}).map(([line, address]) => [Number(line), address]).sort(([a], [b]) => a - b);
  }

  /** The address of the picture of the moment that this line belongs to, or null: by ear a picture stands from its own line to the next one's. */
  pictureAt(line) {
    let found = null;
    for (const [from, address] of this.moments) if (from <= line) found = address;
    return found;
  }

  /** The address of the picture whose own line this is, or null. */
  pictureFrom = (line) => this.moments.find(([from]) => from === line)?.[1] ?? null;

  has = (line) => line >= this.first && line <= this.last;
  text = (line) => this.lines[line] ?? "";
  start = (line) => this.starts[line] ?? 0;
  end = (line) => (line < this.last ? this.start(line + 1) : this.seconds);

  /** The line that is spoken at this moment of the sound. */
  lineAt(second) {
    let low = this.first;
    let high = this.last;
    while (low < high) {
      const middle = Math.ceil((low + high) / 2);
      if (this.start(middle) <= second) low = middle;
      else high = middle - 1;
    }
    return low;
  }

  /** Of the whole part. */
  minutes = () => Math.max(1, Math.round(this.seconds / 60));
}

const AGAIN = 2000;
const LATE = 1200; // milliseconds after which one that has not come is late

/** What a night is called. `number`: 1 where nobody says which. */
export const nightName = (say, number = 1) => say("nights")[number - 1];
/** The same under its moon, where the headline has just said the whole of it. */
export const moonName = (say, number) => say("moons")[number - 1];

/** Where the lines of a night are. Night One is number 1 in every book, so the book stands beside the number: `book` is the `id` of another one than the first, or null. */
const addressOf = (language, number, book) => (book ? `/book/${book}/night/${number}/${language}.json` : number === 1 ? `/night/${language}.json` : `/night/${number}/${language}.json`);

/** The nights by book, number and language, each fetched when it is first asked for: Night Two, or another book, by nobody who has not opened it. `get` answers at once; what is missing is
 * fetched, and `came` is called when it is there, or is late. */
export class Nights {
  constructor(came) {
    this.came = came;
    this.there = new Map();
    this.asked = new Set();
    this.late = new Set(); // what has been asked for so long ago that the page has to say so
  }

  get(language, number = 1, book = null) {
    if (!language) return null;
    const at = addressOf(language, number, book);
    if (!this.there.has(at) && !this.asked.has(at)) this.fetch(at);
    return this.there.get(at) ?? null;
  }

  /** What has come of it already, without asking for it. */
  known = (language, number, book = null) => this.there.get(addressOf(language, number, book)) ?? null;

  /** Whether she waits for it longer than she should without a word. */
  isLate = (language, number, book = null) => this.late.has(addressOf(language, number, book));

  async fetch(at) {
    this.asked.add(at);
    setTimeout(() => this.there.has(at) || this.late.has(at) || (this.late.add(at), this.came()), LATE);
    try {
      this.there.set(at, await this.read(at));
      this.late.delete(at);
      this.came();
    } catch {
      setTimeout(() => {
        this.asked.delete(at);
        this.came();
      }, AGAIN);
    }
  }

  async read(at) {
    const answer = await fetch(at);
    if (!answer.ok) throw new Error(`no night at ${at}`);
    const night = new Night(await answer.json());
    night.lost = () => this.renew(at, night);
    return night;
  }

  /** The sound of this night cannot be had. If the part was recorded anew, its sound has another address by now and its lines begin at other seconds: then both take the
   * place of the old, together, and whoever was listening goes on at her line. Else everything stays as it is. */
  async renew(at, old) {
    const night = await this.read(at).catch(() => null);
    if (!night || night.sound === old.sound || this.there.get(at) !== old) return;
    this.there.set(at, night);
    this.came();
  }
}
