// The book being read: one audio element, played from the beginning of a line.

import { quietFor, wake } from "./silence.js";

const STILL = 1000; // nothing has moved by then: the phone holds the sound back
const LOOK = 100;
const MOVED = 0.03; // seconds of sound
const BEFORE = 1; // seconds before her line: from there the sound comes to it by itself
const AFTER = 5; // seconds after its beginning in which it is still that line that has begun to sound; a longer one is it to its end
const STRAYS = 0.5; // seconds of sound that are heard elsewhere before it is sent to her line again
const AGAIN = 3; // so often at most, for one beginning or one tap

export class Book {
  /** `moved()` while it is spoken, `ended()` after the last line, `heldBack(yes)` when the phone refuses to play. */
  constructor({ moved, ended, heldBack }) {
    Object.assign(this, { moved, ended, heldBack });
    this.audio = new Audio();
    this.audio.preload = "auto";
    this.night = null;
    this.playing = false; // it should be heard now
    this.finished = false;
    this.resting = null; // what is done when the quiet is over that is played now
    this.once = null; // the one line that is said again while the book is paused
    this.from = 0;
    this.until = 0; // what sounds between these two is her line
    this.stray = null; // the second at which it was first seen elsewhere, since it was last sent
    this.again = 0; // how often it has been sent again
    this.audio.addEventListener("loadedmetadata", () => this.seek());
    this.audio.addEventListener("timeupdate", () => this.look());
    this.audio.addEventListener("ended", () => this.end());
    this.audio.addEventListener("error", () => this.night?.lost());
  }

  /** In the first tap that leads in: later the book may begin on somebody else's press. */
  wake() {
    if (!this.woken) wake(this.audio);
    this.woken = true;
  }

  use(night) {
    if (!night || this.night === night || this.resting) return;
    this.stop();
    this.night = night;
    this.audio.src = night.sound;
  }

  /** From the beginning of a line, and on. */
  play(line) {
    this.once = null;
    this.begin(line);
  }

  /** One line, then silence again. */
  say(line) {
    this.once = line;
    this.begin(line);
  }

  /** Quiet for so many seconds, in the element in which the book was heard; then `over()`. Until `stop` nothing else is taken up. */
  rest(seconds, over) {
    this.stop();
    Object.assign(this, { night: null, resting: over });
    this.audio.src = quietFor(seconds);
    this.audio.play().catch(() => {});
  }

  begin(line) {
    if (!this.night) return;
    this.woken = true;
    this.finished = false;
    this.playing = true;
    this.from = this.night.start(line);
    this.until = Math.max(this.from + AFTER, this.night.end(line));
    if (this.audio.error) this.audio.load();
    this.moving = false;
    this.start();
  }

  /** A second try, in a tap. A phone that had loaded nothing before her finger has forgotten where the sound was sent: so it is sent there again. */
  start() {
    this.again = 0;
    this.send();
    clearInterval(this.watch);
    this.watch = setInterval(() => this.look(), LOOK);
    this.audio.play().catch((problem) => {
      if (this.playing && problem.name === "NotAllowedError") this.heldBack(true);
    });
  }

  // Before the file's head is there, a phone may forget where it was sent: so it is sent there once more then.
  seek() {
    if (this.playing && !this.moving && Math.abs(this.audio.currentTime - this.from) > MOVED) {
      this.audio.currentTime = this.from;
    }
  }

  /** To her line, and a second later it has to be heard there. */
  send() {
    this.stray = null;
    this.seek();
    clearTimeout(this.timer);
    this.timer = setTimeout(() => this.playing && !this.moving && this.heldBack(true), STILL);
  }

  /** It is quite elsewhere than it was sent to. A phone tells the old second for a while after that, and plays on from there: one that is sent anew at every look never lands. So it is sent again only
   * when it has gone on there by itself, and not for ever. Not for a little either: a phone that lands a hair before her line each time would never come to it. */
  strays(now) {
    if (this.audio.seeking || (now >= this.from - BEFORE && now < this.until)) return void (this.stray = null);
    this.stray ??= now;
    if (now - this.stray < STRAYS || this.again >= AGAIN) return;
    this.again++;
    this.send();
  }

  stop() {
    this.audio.pause();
    this.playing = false;
    this.finished = false;
    this.once = null;
    this.resting = null;
    clearTimeout(this.timer);
    clearInterval(this.watch);
  }

  get second() {
    return this.moving ? this.audio.currentTime : this.from;
  }

  look() {
    if (!this.playing || this.audio.paused) return;
    const now = this.audio.currentTime;
    if (!this.moving && now > this.from + MOVED && now < this.until) {
      this.moving = true;
      this.heldBack(false);
    }
    if (!this.moving) return this.strays(now);
    if (this.once !== null && now >= this.night.end(this.once) - MOVED) this.stop();
    this.moved();
  }

  end() {
    if (this.resting) return this.resting();
    if (!this.playing) return;
    const once = this.once !== null;
    this.stop();
    if (once) return this.moved();
    this.finished = true;
    this.ended();
  }
}
