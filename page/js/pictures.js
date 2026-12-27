// The picture of each moment of the story: which one belongs to her line, the fetching, and the fade from one to the next.
// By ear a picture stands from its own line to the next one's (`Night.pictureAt`). A picture is fetched once in a visit and
// held here; what cannot be had leaves the paper as it is.

import { html } from "./html.js";

const FADE = 900; // milliseconds: as `comes` and `goes` in sheet.css
const AGAIN = 10000; // milliseconds until one that did not come is asked for once more

class Pictures {
  constructor() {
    this.held = new Map(); // address: {url} when it has come, {failed: when} when it did not, {} while it is fetched
    this.now = null; // the address of the moment that her line belongs to
    this.before = null; // the one that stood there, while it fades
    this.first = null; // the first line of the night they belong to
    this.changed = () => {}; // the page's own drawing
  }

  /** Fetch it, once. */
  want(address) {
    const held = this.held.get(address);
    if (!address || (held && !(held.failed < Date.now() - AGAIN))) return;
    const one = {};
    this.held.set(address, one);
    fetch(address)
      .then((answer) => (answer.ok ? answer.blob() : Promise.reject(new Error("no picture"))))
      .then((blob) => (one.url = URL.createObjectURL(blob)), () => (one.failed = Date.now()))
      .then(() => this.changed());
  }

  has = (address) => Boolean(this.held.get(address)?.url);
  failed = (address) => Boolean(this.held.get(address)?.failed);
  url = (address) => this.held.get(address)?.url ?? null;

  /** Before the book opens: the picture of her line, or the first one. */
  ready(night, line) {
    if (night) this.want(night.pictureAt(line ?? night.first) ?? night.pictureAt(night.first));
  }

  /** Her line is this one now. The picture whose own line comes next is fetched already; a new moment begins with its line,
   * and what stood there goes all the same, whether the new one has come or not. In another night nothing of the one before it stands there, nor fades. */
  follow(night, line) {
    const address = night?.pictureAt(line) ?? null;
    this.want(address);
    this.want(night?.pictureFrom(line + 1));
    const first = night?.first ?? null;
    if (first !== this.first) Object.assign(this, { first, now: null, before: null });
    if (address === this.now) return;
    this.before = this.has(this.now) ? this.now : null;
    this.now = address;
    clearTimeout(this.timer);
    this.timer = setTimeout(() => {
      this.before = null;
      this.changed();
    }, FADE);
  }

  /** What stands under the words: the picture of the moment if it has come, and the one before it while that fades. A node keeps
   * its key, so a drawing in the middle of a fade begins nothing anew. To a screen reader it is decoration. `press`: what opens it, where it can be opened. */
  scene(press = null) {
    const one = (address, how) => this.has(address) && html`<span class="pic ${how}" data-key="${address}"><img alt="" src="${this.url(address)}"></span>`;
    return html`<div class="moment" data-key="moment">${this.before && one(this.before, "out")}${one(this.now, "in")}${this.has(this.now) && press}</div>`;
  }

  /** By eye a picture stands once in the text, like a plate in a book. Its room is there before its image has come. Whoever draws the text asks for
   * it in time with `want`, and closes the plate of one that cannot be had (alone/plates.js). `press`: as above. */
  plate(address, press = null) {
    return html`<figure class="plate" data-key="plate ${address}">${this.has(address) && html`<img alt="" src="${this.url(address)}">${press}`}</figure>`;
  }
}

/** One for the page: there is one reader on it. */
export const pictures = new Pictures();
