// What each button does. What must happen in the tap itself (the microphone, the first sound) stands before any await.

import { done, onceMore } from "./asking.js";

/** The name of the button: what it does. `value` is what the button carries. */
export const PRESSES = {
  // The door
  open_languages: (club) => club.change({ step: "language" }),

  async language(club, code) {
    club.wakeSound();
    club.step = "language"; // until the way in is clear
    club.chosen = code;
    const inviter = club.you?.inviter || (!club.you && club.inviter);
    if (inviter) club.call.prepare();
    if (!(await club.send("language", { code }, { then: inviter ? {} : { step: "door" } }))) return;
    if (club.you?.inviter) await club.send("come_in", {}, { then: { step: "door" } });
  },

  async come_in(club) {
    club.wake();
    if (club.replaced) return comeBack(club);
    if (!club.isKnown) return club.change({ step: "name", trouble: false });
    await club.send("come_in");
  },

  back: (club) => club.change({ step: "door", trouble: false }),

  async give_name(club) {
    club.wake();
    if (await club.send("come_in", { name: club.name.trim() }, { then: { step: "door" } })) club.kept.set("been", true);
  },

  leave(club) {
    if (club.asking) club.call.tell({ t: "hush" });
    club.silence();
    club.still = true; // if the server does not hear of it, the book must not begin again by itself
    club.call.want(null);
    club.step = "door";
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

  listen_only(club) {
    if (club.mic.purpose === "ask") return goOn(club);
    club.closeMic();
    club.draw();
  },

  // The book
  pause(club) {
    club.book.stop();
    club.still = true;
    return club.send("pause", { line: club.line }, { wish: "paused" });
  },

  go_on: (club) => goOn(club),

  say_line(club) {
    if (club.place === "reading") return club.read(club.line);
    club.book.say(club.line);
  },

  /** While she asks: the microphone closes first, then the line is said once more. */
  say_line_closing(club) {
    club.stopAsking();
    club.book.say(club.line);
  },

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

  say_answer(club) {
    club.call.tell({ t: "again", q: club.asking.q });
    club.change({ asking: onceMore(club.asking, Date.now()) });
  },

  mic_off(club) {
    if (club.asking.phase === "listening") return club.stopAsking();
    return club.shutMic();
  },
};

/** "And then?": Svaram is silent, the microphone closed, and the book begins in this same tap. */
function goOn(club) {
  if (club.asking) club.call.tell({ t: "hush" });
  club.closeMic();
  club.asking = null;
  club.read(club.line);
  if (club.you.place === "reading") return club.draw();
  return club.send("go_on", {}, { wish: "reading" });
}

/** From the page that a newer one had replaced: this one is hers again. */
async function comeBack(club) {
  const there = await club.comeBack();
  if (there && club.you?.place === "door" && club.isKnown) await club.send("come_in");
}
