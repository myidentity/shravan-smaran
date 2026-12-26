// The line to the server. A press is a promise; a lost line comes back by itself.

const WAITS = [500, 1000, 2000, 5000]; // milliseconds before each new try; the last one again and again
const PATIENCE = 3000; // a press that has no answer by then did not work
const SILENCE = 25000; // the server says something every 10 seconds: a line that says nothing for so long is dead
const FIRST_WORD = 6000; // it answers a new page at once: whoever has heard nothing by then has no connection, and her screen may still be empty

export class Connection {
  /** `hello()` gives what the first message says, `hear(message)` takes what is not an answer. */
  constructor({ address, hello, hear }) {
    Object.assign(this, { address, hello, hear });
    this.fresh = true; // the first hello of a page, and the first after a press
    this.wanted = false;
    this.greeted = false; // the server has answered this connection's hello
    this.lastWord = Date.now(); // when the server last said anything, on whichever line
    this.patience = FIRST_WORD; // until its first word
    this.tries = 0;
    this.count = 0;
    this.pending = new Map(); // number: {message, sent, settle}
  }

  open({ fresh = this.fresh } = {}) {
    this.fresh = fresh;
    if (!this.wanted) this.lastWord = Date.now();
    this.wanted = true;
    this.tries = 0;
    this.connect();
  }

  /** For good, until `open`. */
  close() {
    this.wanted = false;
    this.drop();
  }

  /** The network has come back, or the page is seen again. The line may look open and be dead: it is asked, never trusted. */
  check() {
    if (this.greeted) this.press("here");
    else if (this.wanted) this.connect();
  }

  /** Looks at the clock: a line that has said nothing for long is made anew. */
  look() {
    if (this.socket && Date.now() - this.heardAt > SILENCE) this.connect();
  }

  /** For so long nothing has come, however often it was tried, that what the screen shows may not be true any more. */
  get isDark() {
    return this.wanted && Date.now() - this.lastWord > this.patience;
  }

  connect() {
    this.drop();
    const socket = new WebSocket(this.address);
    this.socket = socket;
    this.heardAt = Date.now();
    socket.onopen = () => this.send({ t: "hello", n: ++this.count, fresh: this.fresh, ...this.hello() });
    socket.onmessage = (event) => this.socket === socket && this.take(event.data);
    socket.onclose = () => {
      if (this.socket !== socket) return;
      this.drop();
      if (this.wanted) this.timer = setTimeout(() => this.connect(), WAITS[Math.min(this.tries++, WAITS.length - 1)]);
    };
  }

  drop() {
    clearTimeout(this.timer);
    const socket = this.socket;
    this.socket = null;
    this.greeted = false;
    socket?.close();
  }

  take(text) {
    this.heardAt = this.lastWord = Date.now();
    this.patience = SILENCE;
    let message;
    try {
      message = JSON.parse(text);
    } catch {
      return;
    }
    if (message.t === "made") return void this.made?.(message.word); // of the line itself, before any hello is answered: made.js
    const press = this.pending.get(message.n);
    if (press && message.t !== "state") press.settle(message.t === "sorry" ? null : message);
    else if (!["ok", "sorry", "pass"].includes(message.t)) this.hear(message);
    if (message.t === "state") this.greet();
  }

  greet() {
    if (this.greeted) return;
    this.greeted = true;
    this.fresh = false;
    this.tries = 0;
    for (const press of this.pending.values()) this.push(press);
    this.met?.(true);
  }

  /** True when the server has answered this connection's hello, false when that takes too long. */
  greeting() {
    return new Promise((resolve) => {
      this.met = resolve;
      setTimeout(resolve, PATIENCE, false);
    });
  }

  /** The answer to the press, or null when it was refused or nothing came. */
  press(t, more = {}) {
    const n = ++this.count;
    return new Promise((resolve) => {
      const settle = (answer) => {
        clearTimeout(timer);
        this.pending.delete(n);
        resolve(answer);
      };
      const asked = Date.now();
      const timer = setTimeout(() => {
        settle(null);
        if (this.greeted && !(this.heardAt > asked)) this.connect(); // the line only looks alive, as after a phone's sleep
      }, PATIENCE);
      const press = { message: { t, n, ...more }, sent: false, settle };
      this.pending.set(n, press);
      if (this.greeted) this.push(press);
    });
  }

  /** Something that needs no answer. Said only while there is a line: the next hello is followed by what is true then.
   * Gives whether it was said. */
  tell(t, more = {}) {
    if (this.greeted) this.send({ t, ...more });
    return this.greeted;
  }

  push(press) {
    if (press.sent) return;
    press.sent = true;
    this.send(press.message);
  }

  send(message) {
    if (this.socket?.readyState === WebSocket.OPEN) this.socket.send(JSON.stringify(message));
  }
}
