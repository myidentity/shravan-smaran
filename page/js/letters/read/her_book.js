// Between the club's page and her own book at "/". That one is told a single thing of a club, whether somebody has written since she had its page (`club_light`); so this phone
// keeps what else the end of each night has to know, and a night's end leads back to where the letters after that night are.

import { button } from "../../alone/screens/frame.js";
import { clubAddress, clubHere, keepFor } from "../../keep.js";
import { after, hasFinished } from "../nights.js";

const LETTERS = "#letters"; // no secret, and in no log: a browser keeps what stands after # to itself. After it the number of a later night: "#letters-2"

// ---- on the club's page

/** After each drawing: how this club reads, and after which nights somebody else had written when its page was here last: `wrote` for the first, `wrote_later` the numbers of the others. No name,
 * and not how many. */
export function keepsForHerBook({ state, page, you, kept }) {
  if (!you || !page || !state.page) return;
  const theirs = (page.nights ?? []).filter(({ wrote }) => wrote.length > 0).map(({ night }) => night);
  const now = { way: state.club.kind, wrote: theirs.includes(1), wrote_later: theirs.filter((night) => night > 1) };
  for (const [name, value] of Object.entries(now)) if (JSON.stringify(kept.get(name)) !== JSON.stringify(value)) kept.set(name, value);
}

const hadWritten = (kept, night) => Boolean(night === 1 ? kept.get("wrote") : kept.get("wrote_later")?.includes(night));

/** The number of the night after whose letters she comes, by the address; else null. */
export function comesForLetters() {
  const [found, number = 1] = location.hash.match(/^#letters(?:-(\d+))?$/) ?? [];
  return found ? Number(number) : null;
}

/** Gives what looks, after each drawing, whether the server has said how things stand: then the letters after that night open, or the writing where nobody has written, or neither if she has
 * not finished it after all, or if the light that led her here burns for another night: the page itself shows for which. `comes`: the number of the night, or null. */
export function opensThem(club, comes, { letters, write }) {
  let waits = comes !== null;
  return () => {
    if (!waits || !club.state) return;
    waits = false;
    const { nights = [], night, mine } = club.state.page ?? {};
    if (club.state.club.kind !== "letters" || !hasFinished({ night, stage: mine }, comes)) return;
    const theirs = after(nights, comes)?.wrote.length > 0;
    if (!theirs && nights.some((one) => one.new)) return;
    setTimeout(() => (theirs ? letters : write)(club, comes)); // after this hello is over
  };
}

// ---- at "/"

/** The press to the letters at a night's end, for whoever's phone is in a club that writes; null for everybody else, and at the end of another book than the first: a club has that one.
 * `night()`: which night it is that has ended; `number`: another one, on whose end she looks. */
export function toTheLetters({ clubLight, night }, say, { number = night(), kind = "main" } = {}) {
  if (say.of) return null;
  const link = clubHere();
  const kept = link === null ? null : keepFor(link);
  if (kept?.get("way") !== "letters") return null;
  const theirs = clubLight || hadWritten(kept, number);
  return button({ press: "to_letters", value: number > 1 ? number : null, sign: theirs ? "next" : "pen", word: say.letters(theirs ? "see_theirs" : "write"), kind, last: theirs });
}

/** `night`: the number of a later one than the first. */
export const goToTheLetters = (night = null) => location.assign(`${clubAddress()}${LETTERS}${night ? `-${night}` : ""}`);
