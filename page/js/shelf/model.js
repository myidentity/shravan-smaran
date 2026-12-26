// The shelf of books, as this page holds it: the books, whether the shelf is open, and which of its books stands in front. What is said: `server/MESSAGES.md`, "The shelf".

export class Shelf {
  /** `line`: the line to the server; `ask(t, more)`: a press, answered with {answer, why}; `language()`: the one she reads in. */
  constructor({ line, ask, language, draw }) {
    Object.assign(this, { line, ask, language, draw });
    this.held = new Map(); // language: what the server said of the shelf
    this.isOpen = false;
    this.missed = false; // it did not come
  }

  /** {books, examples, asks}, or null while it has not come. */
  get told() {
    return this.held.get(this.language()) ?? null;
  }

  open() {
    Object.assign(this, { isOpen: true, missed: false });
    this.fetch();
    this.draw();
  }

  close() {
    this.isOpen = false;
  }

  /** Once for each language, when she first opens it. */
  async fetch() {
    const code = this.language();
    if (this.held.has(code)) return;
    try {
      const answer = await fetch(`/shelf/${code}.json`);
      if (!answer.ok) throw new Error("no shelf");
      this.held.set(code, await answer.json());
    } catch {
      this.missed = true;
    }
    this.draw();
  }
}
