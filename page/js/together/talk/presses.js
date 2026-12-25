// What the buttons of the talk do. `club` is the page's one model, `club.discussion` the talk's part of it.

export const PRESSES = {
  discuss: (club) => club.send("discuss", club.place === "reading" ? { line: club.line } : {}),
  join: (club) => club.send("join", club.place === "reading" ? { line: club.line } : {}),
  not_now: (club) => club.send("not_now"),
};
