// Between two milestones, for whoever listens: the last line of the one is over, a moment is quiet, and the next one is heard, with no press. Where none is here, or nobody can say whether one is, the end
// stands there, and her cards come to it.

import { after } from "./on_page.js";

const QUIET = 2; // seconds
const LATE = 700; // milliseconds more, after which the quiet is over however things stand: a phone may have refused to play it

export class Turning {
  /** `reader`: the model (`model.js`). */
  constructor(reader) {
    this.reader = reader;
    this.isOn = false;
  }

  /** The row of the milestone that is heard in a moment, or null: none is here, or the server has not said it yet. */
  get next() {
    return this.isOn ? after(this.reader) : null;
  }

  /** The last line is over. The quiet is played, by the element that has read to her: a phone lets a page go on for as long as that sounds. */
  begin() {
    Object.assign(this, { isOn: true, isQuietOver: false });
    const over = () => ((this.isQuietOver = true), this.look());
    this.reader.book.rest(QUIET, over);
    this.timer = setTimeout(over, QUIET * 1000 + LATE);
  }

  /** She presses something, or goes: then nothing goes on by itself. */
  stop() {
    if (!this.isOn) return;
    clearTimeout(this.timer);
    this.isOn = false;
    this.reader.book.stop();
  }

  /** Whether it can go on now, or has to end. Asked at each word of the server, and when the quiet is over. */
  look() {
    if (!this.isOn) return;
    const { reader, next, isQuietOver } = this;
    if (next) {
      reader.nights.get(reader.language, next.number, reader.books.open); // its lines are fetched meanwhile
      if (isQuietOver) (this.stop(), reader.hearsOn(next));
    } else if (reader.follows !== null || isQuietOver) {
      this.stop();
      reader.itsCardsCome();
    }
  }
}
