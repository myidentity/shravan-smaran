// Between the club's page and her own book at "/". That one is told a single thing of a club, whether somebody has written since she had its page (`club_light`); so this phone
// keeps what else the night's end has to know, and the night's end leads back to where the letters are.

import { button } from "../../alone/screens/frame.js";
import { clubAddress, clubHere, keepFor } from "../../keep.js";

const LETTERS = "#letters"; // no secret, and in no log: a browser keeps what stands after # to itself

// ---- on the club's page

/** After each drawing: how this club reads, and whether somebody else had written when its page was here last. No name, no number. */
export function keepsForHerBook({ state, page, you, kept }) {
  if (!you || !page || !state.page) return;
  const now = { way: state.club.kind, wrote: hasSomebody(page) };
  for (const [name, value] of Object.entries(now)) if (kept.get(name) !== value) kept.set(name, value);
}

const hasSomebody = ({ nights = [] }) => nights.some(({ wrote }) => wrote.length > 0);

/** Whether the address says that she comes for the letters. */
export const comesForLetters = () => location.hash === LETTERS;

/** Gives what looks, after each drawing, whether the server has said how things stand: then the letters open, or the writing where nobody has written, or neither if she has
 * not finished after all. */
export function opensThem(club, comes, { letters, write }) {
  let waits = comes;
  return () => {
    if (!waits || !club.state) return;
    waits = false;
    const { nights = [], mine } = club.state.page ?? {};
    if (club.state.club.kind !== "letters" || mine !== "finished") return;
    const night = nights.at(-1)?.night;
    setTimeout(() => (hasSomebody({ nights }) ? letters(club, night) : write(club, night))); // after this hello is over
  };
}

// ---- at "/"

/** The press to the letters at the night's end, for whoever's phone is in a club that writes; null for everybody else. */
export function toTheLetters({ clubLight }, say) {
  const link = clubHere();
  const kept = link === null ? null : keepFor(link);
  if (kept?.get("way") !== "letters") return null;
  const theirs = clubLight || kept.get("wrote");
  return button({ press: "to_letters", sign: theirs ? "next" : "pen", word: say.letters(theirs ? "see_theirs" : "write"), kind: "main", last: theirs });
}

export const goToTheLetters = () => location.assign(`${clubAddress()}${LETTERS}`);
