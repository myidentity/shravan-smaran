// Somebody of a club as the screens of a single reader know a reader (`../alone/screens/`): for what a club shows just as somebody alone sees it,
// the words of the book and a question for this reader only.

import { figure } from "./figures.js";

/** `inClub`: a padlock stands where only this reader sees something, their own figure in the place of the reader's, and there is no typing. */
export function asReader(club) {
  const { asking, connection, mic, night, you } = club;
  return {
    inClub: true,
    figure: (...how) => figure(you.colour, ...how),
    language: you.language,
    way: "ear",
    place: club.place,
    line: club.line,
    question: asking && { ...asking, how: "aloud", book: null, sound: null },
    night,
    notice: wrong(club),
    over: null,
    server: connection,
    talk: { mic },
    trouble: false,
  };
}

/** What a sentence has to be said of now: a press that did not work, or a microphone that has closed by itself. */
export function wrong({ trouble, wasLong, connection }) {
  if (trouble) return "did_not_work";
  return wasLong && !connection.isDark ? "was_long" : null;
}
