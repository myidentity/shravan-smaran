// What each button does. What must happen in the tap itself (the microphone, the first sound) stands before any await.

import { done, onceMore } from "./asking.js";

/** The name of the button: what it does. `value` is what the button carries. */
export const PRESSES = {
  leave(club) {
    club.hush();
    club.silence();
    club.still = true; // if the server does not hear of it, the book must not begin again by itself
    club.call.want(null);
    return club.send("leave", {}, { wish: "door" });
  },

  // The room
  talk(club) {
    club.mic.open("talk");
    club.change({ trouble: false });
  },

  stop_talking(club) {
    club.closeMic();
    club.draw();
  },

  start: (club) => club.send("start"),
  wait: (club) => club.send("wait"),

  // The phone said no
  mic_again(club) {
    club.mic.open(club.mic.purpose);
    club.draw();
  },

  // The book
  pause(club) {
    club.book.stop();
    club.still = true;
    return club.send("pause", { line: club.line }, { wish: "paused" });
  },

  go_on: (club) => goOn(club),

  listen(club) {
    club.book.start();
    club.change({ held: false });
  },

  // A question
  async ask(club) {
    const { line } = club;
    club.startAsking();
    if (await club.send("ask", { line })) return;
    club.closeMic();
    club.change({ asking: null });
  },

  done(club) {
    if (club.asking.ask) club.call.tell({ t: "done", ask: club.asking.ask });
    club.change({ asking: done(club.asking, Date.now()) });
  },

  retry(club) {
    const { ask, q } = club.asking;
    club.call.tell(q === null ? { t: "done", ask } : { t: "retry", q });
    club.change({ asking: onceMore(club.asking, Date.now()) });
  },

  mic_off(club) {
    if (club.asking.phase === "listening") return club.stopAsking();
    return club.shutMic();
  },
};

/** "And then?": Svaram is silent, the microphone closed, and the book begins in this same tap. */
export function goOn(club) {
  club.hush();
  club.closeMic();
  club.asking = null;
  club.read(club.line);
  if (club.you.place === "reading") return club.draw();
  return club.send("go_on", {}, { wish: "reading" });
}
