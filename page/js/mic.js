// The microphone of this page. It is opened by a person's own tap and by nothing else, and closing it stops the
// browser's track.

const WANTED = { audio: { echoCancellation: true, noiseSuppression: true, autoGainControl: true } };
// Why there is no microphone, by the name of the browser's error; any other: it did not open. Whether it is a page without a safe address, which has none at all, or a phone, is all one to her.
const WHYS = { NotAllowedError: "refused", SecurityError: "refused", NotFoundError: "none", OverconstrainedError: "none", TypeError: "none" };
const ANSWERS_BY_ITSELF = 300; // milliseconds: a browser that knows the answer already has given it by then

export class Microphone {
  constructor(changed) {
    this.changed = changed;
    this.turn = 0;
    this.state = "off"; // off, asking, open, refused
    this.why = null; // the last time that the phone gave none: "refused", "none" or "failed"
    this.phoneAsks = false; // the phone shows its question
    this.purpose = null; // "talk" or "ask"
    this.track = null;
  }

  /** Call this in the tap itself, before anything is awaited. */
  open(purpose) {
    this.close();
    const turn = ++this.turn;
    Object.assign(this, { state: "asking", purpose });
    setTimeout(() => {
      if (turn !== this.turn || this.state !== "asking") return;
      this.phoneAsks = true;
      this.changed();
    }, ANSWERS_BY_ITSELF);
    return this.request().then(
      (stream) => this.take(stream, turn),
      (problem) => turn === this.turn && this.isRefused(problem),
    );
  }

  request() {
    try {
      return navigator.mediaDevices.getUserMedia(WANTED);
    } catch (problem) {
      return Promise.reject(problem); // a page without a safe address has no microphone at all
    }
  }

  take(stream, turn) {
    const [track] = stream.getAudioTracks();
    if (turn !== this.turn || !track) {
      stream.getTracks().forEach((each) => each.stop());
      return;
    }
    this.track = track;
    track.addEventListener("ended", () => {
      if (this.track !== track) return;
      this.close();
      this.changed();
    });
    this.become("open");
  }

  isRefused({ name }) {
    this.why = WHYS[name] ?? "failed";
    this.become("refused");
  }

  become(state) {
    this.phoneAsks = false;
    this.state = state;
    this.changed();
  }

  /** From this moment on it hears nothing of the room, and the call goes on: what was said before is still on its way in it. */
  deafen() {
    if (this.track) this.track.enabled = false;
  }

  close() {
    this.turn++;
    this.track?.stop();
    Object.assign(this, { track: null, state: "off", phoneAsks: false, purpose: null });
  }
}
