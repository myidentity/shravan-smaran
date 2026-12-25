// LiveKit counts the minutes of whoever is in a call, used or not. So when nobody has stirred for long the page lets its
// call go, and the next press enters again. The server does the same by its own clock, for a page that does not.

const MINUTE = 60 * 1000;
const REST = 5 * MINUTE; // without a sign of life
const LONGEST = { club: 60 * MINUTE, own: 30 * MINUTE }; // also when somebody speaks all the while

export class Rest {
  constructor() {
    this.stir();
  }

  /** A sign of life. True when the call was at rest until now. */
  stir() {
    const rested = this.asleep ?? false;
    Object.assign(this, { asleep: false, stirred: Date.now(), used: Date.now() });
    return rested;
  }

  /** `room` is the call she is to be in, `inUse` whether an open microphone is heard there. True when it is to rest now. */
  begins(room, inUse) {
    const now = Date.now();
    if (inUse) this.used = now;
    if (this.asleep || !room) return false;
    this.wasLong = now - this.stirred > LONGEST[room];
    this.asleep = now - this.used > REST || this.wasLong;
    return this.asleep;
  }
}
