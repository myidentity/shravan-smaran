// The line to the server, for whoever reads alone: the same one as a club's, with `reader` in the place of `state`, and with
// the reason of a refusal.

import { Connection } from "../socket.js";

export class Line extends Connection {
  whys = new Map(); // number of a press: why it was refused

  take(text) {
    const message = read(text);
    if (message?.t === "sorry") this.whys.set(message.n, message.why ?? "here");
    super.take(text);
    if (message?.t === "reader") this.greet();
  }

  /** {answer, why}. `why` is the server's reason, "here" when it cannot be done from there, null when no answer came. */
  async ask(t, more = {}) {
    const coming = this.press(t, more);
    const n = this.count;
    const answer = await coming;
    const why = this.whys.get(n) ?? null;
    this.whys.delete(n);
    return { answer, why };
  }
}

function read(text) {
  try {
    return JSON.parse(text);
  } catch {
    return null;
  }
}
