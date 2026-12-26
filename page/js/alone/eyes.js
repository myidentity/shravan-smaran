// The text on the screen: which lines stand there whole, when it has stood still, and that she stays at her line when the
// letters change their size (the book's font may come late). And its end: nothing comes after the last line, so that one counts
// also where the text fades, and when she has scrolled past it; and the panel that then comes, which is higher, covers it for nobody.

const STILL = 1000;
const FADES = 26; // the last pixels of the page, where the text fades out
const GAP = 4; // between the tree's edge and the line that a page opens at
const WELL_BELOW = 30; // so far under the place where it came into view the last line has to go before the end is no longer the end

export class Eyes {
  /** `still()`: the page has stood still for a second, before her eyes. */
  constructor(still) {
    this.still = still;
    this.article = null;
    this.anchor = null; // {line, down}: the first line on the screen, and how far below the top it stands
    this.sizes = new ResizeObserver(() => this.settle());
  }

  /** After each drawing: `article` is the page of text that stands there now, or null. */
  attend(article) {
    if (article === this.article) return;
    this.sizes.disconnect();
    this.article = article;
    this.panel = null; // {now, lowest}: how high the panel under this text is, and the lowest it was
    if (!article) return;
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

  /** Something has changed its size: her line goes back to where it stood. */
  settle() {
    if (!this.article?.isConnected) return;
    const line = this.anchor && this.find(this.anchor.line);
    if (line) {
      const off = line.getBoundingClientRect().top - this.window.top - this.anchor.down;
      if (Math.abs(off) > 0.5) this.article.scrollTop += off;
      this.put = this.article.scrollTop;
    }
    if (this.hasGrown() && this.isAtTheLastLine) this.overThePanel();
    this.wait();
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
    if (Math.abs(article.scrollTop - this.put) > 1) this.hold();
    this.wait();
  }

  /** She has moved the text herself: the line that is the first one now is hers. */
  hold() {
    this.put = null;
    const seen = this.seen();
    if (seen) this.anchor = { line: seen.first, down: this.find(seen.first).getBoundingClientRect().top - this.window.top };
  }

  /** The second begins anew. */
  wait() {
    clearTimeout(this.timer);
    this.timer = setTimeout(() => this.article?.isConnected && !document.hidden && this.still(), STILL);
  }
}
