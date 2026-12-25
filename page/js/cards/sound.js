// A side of a card, said aloud. One audio element for all of them: a phone plays only what begins in a tap, and after that another file in that same
// element, but never one in a new element.

const PATIENCE = 8000; // milliseconds in which nothing is heard, or nothing goes on: it does not come

export class CardSound {
  /** `heard()` when it begins to be heard, `over()` when the side has been read, `failed()` when it cannot be had. */
  constructor({ heard, over, failed }) {
    Object.assign(this, { heard, over, failed });
    this.audio = null;
    this.playing = false; // it should be heard now
    this.isHeard = false;
  }

  /** The first time in the tap itself. */
  play(address) {
    this.audio ??= this.make();
    Object.assign(this, { playing: true, isHeard: false });
    this.audio.src = address;
    this.wait();
    this.audio.play().catch((problem) => {
      if (problem.name !== "AbortError") this.fail();
    });
  }

  make() {
    const audio = new Audio();
    audio.addEventListener("timeupdate", () => this.moved());
    audio.addEventListener("ended", () => this.end());
    audio.addEventListener("error", () => this.fail());
    return audio;
  }

  stop() {
    this.playing = this.isHeard = false;
    clearTimeout(this.timer);
    this.audio?.pause();
  }

  /** A voice may also break off: then nothing says so, and nothing goes on. */
  wait() {
    clearTimeout(this.timer);
    this.timer = setTimeout(() => this.fail(), PATIENCE);
  }

  moved() {
    if (!this.playing || this.audio.currentTime === 0) return;
    this.wait();
    if (this.isHeard) return;
    this.isHeard = true;
    this.heard();
  }

  end() {
    if (!this.playing) return;
    this.stop();
    this.over();
  }

  fail() {
    if (!this.playing) return;
    this.stop();
    this.failed();
  }
}
