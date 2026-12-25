// The text on the screen: which lines stand there whole, when it has stood still, and that she stays at her line when the
// letters change their size (the book's font may come late).

const STILL = 1000;
const FADES = 26; // the last pixels of the page, where the text fades out
const GAP = 4; // between the tree's edge and the line that a page opens at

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

  /** The first and the last line that stand there whole: {first, last}, or null. */
  seen() {
    if (!this.article?.isConnected) return null;
    const { top, bottom } = this.window;
    const whole = [...this.article.querySelectorAll("[data-line]")].filter((line) => {
      const box = line.getBoundingClientRect();
      return box.top >= top - 0.5 && box.bottom <= bottom + 0.5;
    });
    return whole.length ? { first: Number(whole[0].dataset.line), last: Number(whole.at(-1).dataset.line) } : null;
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
    this.wait();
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
