// The book being read: one audio element, played from the beginning of a line.

import { wake } from "./silence.js";

const STILL = 1000; // nothing has moved by then: the phone holds the sound back
const LOOK = 100;
const MOVED = 0.03; // seconds of sound

export class Book {
  /** `moved()` while it is spoken, `ended()` after the last line, `heldBack(yes)` when the phone refuses to play. */
  constructor({ moved, ended, heldBack }) {
    Object.assign(this, { moved, ended, heldBack });
    this.audio = new Audio();
    this.audio.preload = "auto";
    this.night = null;
    this.playing = false; // it should be heard now
    this.finished = false;
    this.once = null; // the one line that is said again while the book is paused
    this.from = 0;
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
    if (!night || this.night === night) return;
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

  begin(line) {
    if (!this.night) return;
    this.woken = true;
    this.finished = false;
    this.playing = true;
    this.from = this.night.start(line);
    if (this.audio.error) this.audio.load();
    this.moving = false;
    this.seek();
    this.start();
  }

  /** A second try, in a tap. */
  start() {
    clearTimeout(this.timer);
    this.timer = setTimeout(() => this.playing && !this.moving && this.heldBack(true), STILL);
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

  stop() {
    this.audio.pause();
    this.playing = false;
    this.finished = false;
    this.once = null;
    clearTimeout(this.timer);
    clearInterval(this.watch);
  }

  get second() {
    return this.moving ? this.audio.currentTime : this.from;
  }

  look() {
    if (!this.playing || this.audio.paused) return;
    const now = this.audio.currentTime;
    if (!this.moving && now > this.from + MOVED && now < this.from + 5) {
      this.moving = true;
      this.heldBack(false);
    }
    if (!this.moving) return;
    if (this.once !== null && now >= this.night.end(this.once) - MOVED) this.stop();
    this.moved();
  }

  end() {
    if (!this.playing) return;
    const once = this.once !== null;
    this.stop();
    if (once) return this.moved();
    this.finished = true;
    this.ended();
  }
}
