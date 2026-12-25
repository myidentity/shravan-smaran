// How long a letter has stood on the screen in its writer's words while this reader's language is still to come.

const PATIENT = 2000; // milliseconds after which it is said
const since = new Map(); // the letter's number: when it was first drawn so

/** Of a letter that is drawn now: whether it has stood there so long. */
export function waitsLong({ number }, now = Date.now()) {
  if (!since.has(number)) since.set(number, now);
  return now - since.get(number) >= PATIENT;
}

/** She opens them: the seconds begin anew. */
export const beginAnew = () => since.clear();

/** Which letters have stood there so long, in one word: when it changes, the page is drawn again. */
export const thatWaitLong = (club) => (club.aside?.what === "letters" ? (club.letters.told?.letters ?? []) : [])
  .filter((one) => one.comes && since.has(one.number) && waitsLong(one)).map(({ number }) => number).join(" ");
