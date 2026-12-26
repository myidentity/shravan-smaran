// "What I kept from it": the night's cards as the book has them, which of them stand on the picture and under which name, and the picture itself, a file that this phone makes. The
// server tells the cards and her own name (`night_cards`, server/MESSAGES.md, "What she kept") and is told nothing of what becomes of them.

export const NIGHT = 1; // there is no other yet
export const MOST = 3; // cards on the picture

export class Share {
  /** `line`: the page's line to the server; `ask(t, more)`: a press, answered with {answer, why}; `kept`: what this phone holds at "/", where `chosen` and `signed` are hers. */
  constructor({ line, ask, kept, draw }) {
    Object.assign(this, { line, ask, kept, draw });
    this.isOpen = false;
    this.told = null; // the server's `night_cards`
    this.say = null;
  }

  /** The words, the app's name and the language of the page, given anew at each drawing: they stand on the picture. */
  speaks(say, app, language) {
    Object.assign(this, { say, app, language });
  }

  open() {
    this.isOpen = true;
    this.draw();
  }

  /** Back to the screen she came from. */
  close() {
    this.isOpen = false;
  }
}
