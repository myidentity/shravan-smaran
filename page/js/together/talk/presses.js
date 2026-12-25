// What the buttons of the talk do. `club` is the page's one model, `club.discussion` the talk's part of it. "Talk", "Mute" and
// "And then?" are the club's own.

const here = (club) => (club.place === "reading" ? { line: club.line } : {});

export const PRESSES = {
  discuss: (club) => club.send("discuss", here(club)),
  join: (club) => club.send("join", here(club)),
  not_now: (club) => club.send("not_now"),
  ask_svaram: (club) => club.discussion.ask(),

  svaram_done(club) {
    club.discussion.finishAsking();
    club.draw();
  },

  /** The page has just been opened in the middle of a talk, and may not sound before a tap: any press wakes the voices. */
  hear_them(club) {
    club.wake();
    club.draw();
  },
};
