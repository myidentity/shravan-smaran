// The turns of the three on this page (`server/MESSAGES.md`, "What the three say"). The worker says which one begins; here it is played from its file while its words stand
// on the screen, and the worker is told when it was first heard and when it was over. Where no sound comes the words stand alone, for as long as saying them takes.

import { wake } from "../silence.js";

const STILL = 1200; // milliseconds: nothing has been heard by then
const LONGER = 1200; // after its own length a sound that does not end is taken to be over
const AGAIN = 2000;

export class Turns {
  /** `changed()` draws; `tell(t, number)` tells the worker. */
  constructor({ changed, tell }) {
    Object.assign(this, { changed, tell });
    this.audio = new Audio();
    this.audio.preload = "auto";
    this.files = new Map(); // language: what `/evening/<language>.json` holds
    this.asked = new Set();
    this.sounds = new Map(); // address: the same sound, held on this page
    this.language = null;
    this.none = false; // the worker has said that none is left
    this.now = null; // the one that is being said
    this.last = null; // the one whose words stand there: that one, or the one before the next
    this.audio.addEventListener("playing", () => this.isHeard());
    this.audio.addEventListener("ended", () => this.audio.ended && this.finish());
  }

  /** In the tap that leads in: later they speak on nobody's press. A turn that is being said just now goes on. */
  wake() {
    if (this.woken) return;
    this.woken = true;
    if (this.now && !this.now.alone) this.audio.play().catch(() => {});
    else wake(this.audio);
  }

  /** All of them, in the language of the evening; none until the file is there. */
  get all() {
    return this.files.get(this.language)?.turns ?? [];
  }

  /** The words now, and the sounds as soon as she is in the evening: they are there before the last line is over. */
  async load(language, withSounds) {
    Object.assign(this, { language, withSounds });
    if (!this.files.has(language) && !this.asked.has(language)) await this.fetch(language);
    if (this.withSounds) this.all.forEach(({ sound }) => sound && this.hold(sound));
  }

  async fetch(language) {
    this.asked.add(language);
    const file = await fetch(`/evening/${language}.json`).then((answer) => (answer.ok ? answer.json() : null)).catch(() => null);
    if (file) this.files.set(language, file);
    if (file && this.waits) this.told(this.waits);
    else setTimeout(() => (this.asked.delete(language), this.load(this.language, this.withSounds)), AGAIN);
    this.changed();
  }

  async hold(address) {
    if (this.sounds.has(address)) return;
    this.sounds.set(address, address);
    const sound = await fetch(address).then((answer) => (answer.ok ? answer.blob() : null)).catch(() => null);
    if (sound) this.sounds.set(address, URL.createObjectURL(sound));
  }

  /** The worker's `turn`. It may come twice, for the first word can be lost. */
  told(number) {
    if (number === null) {
      this.reset();
      this.none = true;
      return this.changed();
    }
    if (this.now?.number === number) return this.now.began && this.tell("turn_began", number);
    const turn = this.all.find((one) => one.number === number);
    if (turn) this.begin(turn);
    else this.waits = number; // for its words
  }

  begin(turn) {
    this.reset();
    const now = { ...turn, began: false, alone: false };
    Object.assign(this, { now, last: now });
    if (turn.sound) this.play(now);
    else this.standAlone(now);
    this.changed();
  }

  play(now) {
    this.timer = setTimeout(() => this.standAlone(now), STILL);
    this.audio.src = this.sounds.get(now.sound) ?? now.sound;
    this.audio.play().catch((problem) => problem.name !== "AbortError" && this.standAlone(now));
  }

  isHeard() {
    if (this.now && !this.now.began) this.runs(this.now, LONGER);
  }

  /** No sound came, or the phone holds it back. */
  standAlone(now) {
    if (this.now !== now || now.began) return;
    this.audio.pause();
    now.alone = true;
    this.runs(now, 0);
  }

  runs(now, longer) {
    clearTimeout(this.timer);
    now.began = true;
    this.tell("turn_began", now.number);
    this.timer = setTimeout(() => this.now === now && this.finish(), now.seconds * 1000 + longer);
    this.changed();
  }

  finish() {
    const { now } = this;
    if (!now?.began) return;
    this.hush();
    this.tell("turn_over", now.number);
    this.changed();
  }

  /** Silent at once. The worker is told nothing: it was not over. */
  hush() {
    clearTimeout(this.timer);
    if (this.now) this.audio.pause();
    this.now = null;
  }

  /** And no word of theirs stands there any more. */
  reset() {
    this.hush();
    Object.assign(this, { last: null, none: false, waits: null });
  }
}
