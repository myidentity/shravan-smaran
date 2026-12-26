// The part of a night that is read: its lines, and the moment at which each begins in the sound.

export class Night {
  constructor({ first, last, seconds, sound, lines, starts, pictures }) {
    Object.assign(this, { first, last, seconds, sound, lines, starts });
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

/** What a night is called. `number`: 1 where nobody says which. */
export const nightName = (say, number = 1) => say("nights")[number - 1];

/** The nights by number and language, each fetched when it is first asked for: Night Two by nobody who has not opened it. `get` answers at once; what is missing is
 * fetched, and `came` is called when it is there. */
export class Nights {
  constructor(came) {
    this.came = came;
    this.there = new Map();
    this.asked = new Set();
  }

  get(language, number = 1) {
    if (!language) return null;
    const at = number === 1 ? language : `${number}/${language}`;
    if (!this.there.has(at) && !this.asked.has(at)) this.fetch(at);
    return this.there.get(at) ?? null;
  }

  /** What has come of it already, without asking for it. */
  known = (language, number) => this.there.get(number === 1 ? language : `${number}/${language}`) ?? null;

  async fetch(at) {
    this.asked.add(at);
    try {
      const answer = await fetch(`/night/${at}.json`);
      if (!answer.ok) throw new Error(`no night at ${at}`);
      this.there.set(at, new Night(await answer.json()));
      this.came();
    } catch {
      setTimeout(() => {
        this.asked.delete(at);
        this.came();
      }, AGAIN);
    }
  }
}
