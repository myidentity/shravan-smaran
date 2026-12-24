// The one open microphone inside a call. It may be open before the library, the room or Svaram is there: what is said
// meanwhile is kept, and goes along when the track is published.

import { library } from "./livekit.js";

const KEPT_AS = "audio/webm;codecs=opus"; // the one form in which Svaram takes the words from before
const LONGEST = 15000; // so long an open microphone waits for the call; what is said later would be lost unnoticed
const AGAIN = 1000;

export class Speech {
  constructor(call) {
    this.call = call;
    this.mine = null;
  }

  get published() {
    return Boolean(this.mine?.publication);
  }

  /** `media` is the browser's track, `room` where it is meant to be heard, `name` its name there; null: not known yet. */
  open(media, room, name) {
    if (this.mine?.media !== media) {
      this.close();
      const mine = { media, room, local: null, publication: null, busy: false };
      this.mine = mine;
      setTimeout(() => mine === this.mine && !mine.publication && this.call.unheard(), LONGEST);
    }
    this.mine.name = name;
    this.settle();
  }

  async settle() {
    const mine = this.mine;
    if (!mine) return;
    const kit = await library().catch(() => null);
    if (!kit || mine !== this.mine) return;
    if (!mine.local) this.make(mine, kit);
    const { room, inside } = this.call;
    if (!mine.name || mine.busy || mine.publication || inside !== mine.room) return;
    mine.busy = true;
    const options = { name: mine.name, source: "microphone", preConnectBuffer: mine.kept };
    mine.publication = await room.localParticipant.publishTrack(mine.local, options).catch(() => null);
    mine.busy = false;
    if (mine !== this.mine) return mine.publication && this.takeBack(mine, room);
    if (!mine.publication) setTimeout(() => this.settle(), AGAIN);
    this.call.changed();
  }

  make(mine, kit) {
    mine.local = new kit.LocalAudioTrack(mine.media, undefined, true);
    mine.kept = mine.room === "own" && Boolean(window.MediaRecorder?.isTypeSupported(KEPT_AS));
    if (mine.kept) mine.local.startPreConnectBuffer();
  }

  /** Truly: the browser's track is stopped, and nothing of it stays in the call. */
  close() {
    const mine = this.mine;
    if (!mine) return;
    this.mine = null;
    if (mine.kept) mine.local.stopPreConnectBuffer();
    mine.local?.stop();
    mine.media.stop();
    if (mine.publication && this.call.room) this.takeBack(mine, this.call.room);
  }

  takeBack(mine, room) {
    Promise.resolve(room.localParticipant.unpublishTrack(mine.local, true)).catch(() => {});
  }
}
