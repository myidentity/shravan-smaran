// Who may come into a club, by the one word of the server (`club.door`: "The shelf of clubs" in `server/MESSAGES.md`).

/** Whether this is a club that anybody may find, or could: one that was started so. Nobody is named at its door, no name waits there, and its letters are looked at. */
export const mayBeFound = (club) => club.state.club.door !== "invited";

const KANNADA = /[\u0c80-\u0cff]/;
/** In which letters somebody has written this: what a starter wrote stays as written, whatever the page's own language is. */
export const writtenIn = (words) => (KANNADA.test(words) ? "kn" : "en");
