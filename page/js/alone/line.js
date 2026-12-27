// The line to the server with the reason of a refusal, for both pages. Whoever reads alone is told `reader` in the place of a club's `state`.

import { Connection } from "../socket.js";

export class Line extends Connection {
  whys = new Map(); // number of a press: {why, which}, as it was refused

  take(text) {
    const message = read(text);
    if (message?.t === "sorry") this.whys.set(message.n, { why: message.why ?? "here", which: message.which ?? null });
    super.take(text);
    if (message?.t === "reader") this.greet();
  }

  /** {answer, why, which}. `why` is the server's reason, "here" when it cannot be done from there, null when no answer came; `which`: of which of the texts it is said, or null. */
  async ask(t, more = {}) {
    const coming = this.press(t, more);
    const n = this.count;
    const answer = await coming;
    const { why = null, which = null } = this.whys.get(n) ?? {};
    this.whys.delete(n);
    return { answer, why, which };
  }
}

function read(text) {
  try {
    return JSON.parse(text);
  } catch {
    return null;
  }
}
