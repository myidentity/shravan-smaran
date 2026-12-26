// Somebody of a club as the screens of a single reader know a reader (`../alone/screens/`): for what a club shows just as somebody alone sees it,
// the words of the book and a question for this reader only.

/** `inClub`: a padlock stands where only this reader sees something, and there is no typing. */
export function asReader(club) {
  const { asking, connection, isLate, mic, night, state, you } = club;
  return {
    inClub: true,
    language: you.language,
    way: "ear",
    place: club.place,
    line: club.line,
    question: asking && { ...asking, how: "aloud", book: null, sound: null },
    night,
    isLate,
    open: state.night && { ...state.night, language: you.language }, // the server says what a later night is called in the language they read in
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
