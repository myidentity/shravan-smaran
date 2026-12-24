// The elements through which the others and Svaram are heard, made ready in the first tap that leads in.

import { wake } from "./silence.js";

const READY = 4;

export class Voices {
  constructor() {
    this.free = [];
    this.used = new Map(); // track: element
    this.quiet = false;
    this.woken = false;
  }

  /** In a tap. */
  wake() {
    if (this.woken) return;
    this.woken = true;
    while (this.free.length < READY) this.free.push(new Audio());
    this.free.forEach(wake);
  }

  hear(track) {
    if (this.used.has(track)) return;
    const element = this.free.pop() ?? new Audio();
    element.muted = this.quiet;
    this.used.set(track, element);
    track.attach(element);
  }

  drop(track) {
    const element = this.used.get(track);
    if (!element) return;
    this.used.delete(track);
    track.detach(element);
    element.srcObject = null;
    this.free.push(element);
  }

  dropAll() {
    [...this.used.keys()].forEach((track) => this.drop(track));
  }

  /** Nobody talks over the book: outside of a question Svaram is not heard. */
  hush(quiet) {
    this.quiet = quiet;
    for (const element of this.used.values()) element.muted = quiet;
  }
}
