// Who may come into a club, by the one word of the server (`club.door`: "The shelf of clubs" in `server/MESSAGES.md`).

/** Whether this is a club that anybody may find, or could: one that was started so. Nobody is named at its door, no name waits there, and its letters are looked at. */
export const mayBeFound = (club) => club.state.club.door !== "invited";

/** Whether an invitation is sent from this page: by whoever started the club, and not while it would let nobody in. */
export const mayInvite = (club) => club.you.inviter && club.state.club.door !== "shut";

/** Whether somebody else is in the club: then the invitation has done what it was for, and stands there as one quiet line. */
export const somebodyCame = ({ people }) => people.some((one) => one.in);

const KANNADA = /[\u0c80-\u0cff]/, DEVANAGARI = /[\u0900-\u0963\u0966-\u097f]/;
/** In which letters somebody has written this: what a starter wrote stays as written, whatever the page's own language is. */
export const writtenIn = (words) => (KANNADA.test(words) ? "kn" : DEVANAGARI.test(words) ? "hi" : "en");
