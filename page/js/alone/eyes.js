// The text on the screen: which lines stand there whole, when they count (it has stood still, or she moves it so slowly that she reads), and that she stays at her line when
// the letters change their size (the book's font may come late). And its end: nothing comes after the last line, so that one counts
// also where the text fades, and when she has scrolled past it; and the panel that then comes, which is higher, covers it for nobody.

const STILL = 1000;
const GLIDES = 150; // a text that glides, or that a finger draws, moves in every frame: after so long without it stands
const PASSES = 1000; // from one look to the next while she moves the text
const SLOWLY = 1 / 3; // so much of the window in that time, at most: what goes by faster nobody reads
const FADES = 26; // the last pixels of the page, where the text fades out
const GAP = 4; // between the tree's edge and the line that a page opens at
const WELL_BELOW = 30; // so far under the place where it came into view the last line has to go before the end is no longer the end

export class Eyes {
  /** `look(moves)`: what stands there now is before her eyes. It has stood still for a second, or a press ends its second; or, with `moves`, she moves it slowly. */
  constructor(look) {
    this.look = look;
    this.article = null;
    this.anchor = null; // {line, down}: the first line on the screen, and how far below the top it stands
    this.sizes = new ResizeObserver(() => this.settle());
  }

  /** After each drawing: `article` is the page of text that stands there now, or null. */
  attend(article) {
    if (article === this.article) return;
    this.sizes.disconnect();
    for (const timer of [this.passing, this.pause]) clearTimeout(timer);
    Object.assign(this, { passing: null, isFast: false, glides: false, isOwed: false });
    this.article = article;
    this.panel = null; // {now, lowest}: how high the panel under this text is, and the lowest it was
    if (!article) return;
    this.was = article.scrollTop; // where the text stood at its last movement
    article.addEventListener("scroll", () => this.moved(article), { passive: true });
    this.sizes.observe(article);
    this.sizes.observe(article.querySelector(".text"));
    this.settle();
  }

  /** The text opens at this line. */
  open(line) {
    this.anchor = { line, down: GAP };
    this.settle();
  }

  /** The part of the page that can be read: below the tree's edge, above the place where the text fades. */
  get window() {
    const edge = (document.querySelector(".crown .edge") ?? document.querySelector(".crown")).getBoundingClientRect().bottom; // on the book's sheet there is no tree
    return { top: edge, bottom: this.article.getBoundingClientRect().bottom - FADES };
  }

  find = (line) => this.article.querySelector(`[data-line="${line}"]`);

  get lines() {
    return [...this.article.querySelectorAll("[data-line]")];
  }

  /** The screen is drawn for whoever has come to the last line (screens/text.js). */
  get isAtTheLastLine() {
    return this.article.closest(".at-the-last-line") !== null;
  }

  /** Above here the last line is in view. Once it has counted, the panel may have become higher, by however much: what is asked then is where the line stands to the
   * lowest panel that was there. So the panel that comes with the end never takes away what it came for. */
  get edge() {
    const { bottom } = this.article.getBoundingClientRect();
    return this.isAtTheLastLine ? bottom + this.panel.now - this.panel.lowest + WELL_BELOW : bottom;
  }

  /** The first and the last line that stand there whole: {first, last}, or null. Has the last one gone up out of the window, it is the screen that ended with it. */
  seen() {
    if (!this.article?.isConnected) return null;
    const { top, bottom } = this.window;
    const lines = this.lines.map((line) => ({ n: Number(line.dataset.line), box: line.getBoundingClientRect() }));
    const end = lines.at(-1);
    const hasEnded = end?.box.bottom <= this.edge + 0.5;
    const whole = lines.filter((line) => line.box.top >= top - 0.5 && (line.box.bottom <= bottom + 0.5 || (hasEnded && line === end)));
    if (whole.length) return { first: whole[0].n, last: whole.at(-1).n };
    if (!hasEnded) return null;
    const first = lines.find(({ box }) => box.top >= end.box.bottom - (bottom - top) - 0.5) ?? end;
    return { first: first.n, last: end.n };
  }

  /** Something has changed its size: her line goes back to where it stood. That waits while the text glides, which it would stop. */
  settle() {
    if (!this.article?.isConnected) return;
    if (this.glides) this.isOwed = true;
    else this.putBack();
    this.wait();
  }

  putBack() {
    const line = this.anchor && this.find(this.anchor.line);
    if (line) {
      const off = line.getBoundingClientRect().top - this.window.top - this.anchor.down;
      if (Math.abs(off) > 0.5) this.article.scrollTop += off;
      this.put = this.article.scrollTop;
    }
    if (this.hasGrown() && this.isAtTheLastLine) this.overThePanel();
  }

  /** The panel is higher than it was when this was asked before. */
  hasGrown() {
    const { height } = document.querySelector(".wall").getBoundingClientRect();
    const { now = height, lowest = height } = this.panel ?? {};
    this.panel = { now: height, lowest: Math.min(lowest, height) };
    return height > now;
  }

  /** The text moves up just so far that its last line stands whole over the panel that has come. */
  overThePanel() {
    const under = this.lines.at(-1).getBoundingClientRect().bottom - this.window.bottom;
    if (under <= 0.5) return;
    this.article.scrollTop += under;
    this.anchor.down -= under;
    this.put = this.article.scrollTop;
  }

  moved(article) {
    if (article !== this.article || !article.isConnected) return;
    const { scrollTop } = article;
    if (Math.abs(scrollTop - this.put) > 1) this.follow(Math.abs(scrollTop - this.was));
    this.was = scrollTop;
    this.wait();
  }

  /** She has moved the text herself, by so much. A second of it begins with her first movement, and the next one with the first after that. */
  follow(by) {
    this.hold();
    this.glides = true;
    clearTimeout(this.pause);
    this.pause = setTimeout(() => this.stands(), GLIDES);
    if (this.passing) this.far += by;
    else [this.far, this.passing] = [0, setTimeout(() => this.passes(), PASSES)];
  }

  /** A second of her movement is over: has it gone by slowly, what stands there now counts. In the second after a fast one a flick runs out, which is no reading however slow it is by then. */
  passes() {
    this.passing = null;
    if (!this.article?.isConnected || document.hidden) return;
    const { top, bottom } = this.window, wasFast = this.isFast;
    this.isFast = this.far > (bottom - top) * SLOWLY;
    if (!this.isFast && !wasFast) this.look(true);
  }

  /** It moves no more, if only for this moment: what has waited for that is done. */
  stands() {
    const { isOwed } = this;
    Object.assign(this, { glides: false, isOwed: false });
    if (isOwed && this.article?.isConnected) this.putBack();
  }

  /** The line that is the first one now is hers. */
  hold() {
    this.put = null;
    const seen = this.seen();
    if (seen) this.anchor = { line: seen.first, down: this.find(seen.first).getBoundingClientRect().top - this.window.top };
  }

  /** The second begins anew. */
  wait() {
    clearTimeout(this.timer);
    this.timer = setTimeout(() => !document.hidden && this.rests(), STILL);
  }

  /** She has come to rest, or presses, or goes: what stands there counts. */
  rests() {
    if (!this.article?.isConnected) return;
    clearTimeout(this.passing);
    Object.assign(this, { passing: null, isFast: false });
    this.stands();
    this.look(false);
  }
}
