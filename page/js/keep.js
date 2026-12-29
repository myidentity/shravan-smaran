// What this browser keeps for one club: the secret that says who it is, and whether it has been inside. Where the
// browser lets nothing be kept (a private window), it is held as long as the page is open.

const PLACE = "club:"; // before a club's link; "/" is the book of whoever reads alone
const ALONE = "/";
const LAST = "last-club"; // the link of the club that was used last on this phone
const BESIDE = "beside"; // whoever else has a book of their own on this phone, but not at "/": a list, each as HERS

/** What is held at "/" of the one whose book it is: the secret that says who she is, and what she has chosen here, which no server is told: `hour`, when in her day the book suits
 * her and since which day ({which, day}: `back/hour.js`); `chosen`, for each night those of the cards on the picture of what she kept, under its number, or for another book than the first
 * under that book's `id` and the number ("<id>/1"); `signed`, the name on it ("" when she has emptied it, nothing when she has never touched it: `kept/model.js`); `asked`, that she has asked Svaram in
 * an open evening once, and need not be told any more who that is. They go together: none of it stays for the next reader of the phone. */
export const HERS = ["secret", "hour", "chosen", "signed", "asked"];

/** The server knows nobody by her secret any more: nothing that is hers stays at "/". */
export const forgetHer = (own) => HERS.forEach((name) => own.set(name, undefined));

export function keepFor(link) {
  const place = `${PLACE}${link}`;
  let held = read(place);
  return {
    get: (name) => held[name],
    set(name, value) {
      held = { ...held, [name]: value };
      write(place, held);
    },
  };
}

/** "This phone's club": the one used last of those in which this browser is somebody, or null. One from before anybody kept which was last counts too. */
export function clubHere() {
  try {
    const links = Object.keys(localStorage).filter((name) => name.startsWith(PLACE)).map((name) => name.slice(PLACE.length));
    const held = links.filter((link) => link !== ALONE && read(`${PLACE}${link}`).secret);
    const last = localStorage.getItem(LAST);
    return held.includes(last) ? last : held[0] ?? null;
  } catch {
    return null;
  }
}

/** This club has just been used: "Club" leads here from now on. Whoever came into it before they had a book of their own on this phone is the same person at `/`. */
export function useClub(link) {
  const own = keepFor(ALONE);
  if (!own.get("secret")) own.set("secret", keepFor(link).get("secret"));
  try {
    localStorage.setItem(LAST, link);
  } catch {
    // Then the first one that is held is this phone's.
  }
}

/** No club has this link any more: nothing leads there, and the next one can be come into. */
export function forgetClub(link) {
  try {
    localStorage.removeItem(`${PLACE}${link}`);
  } catch {
    // Then nothing was kept.
  }
}

/** Whoever this phone was in this club as has left it. Their own book is at "/"; where that is somebody else's, theirs is kept beside it. */
export function leaveClub(link) {
  const { secret } = read(`${PLACE}${link}`);
  forgetClub(link);
  const own = keepFor(ALONE).get("secret");
  if (secret && own && own !== secret) write(BESIDE, [...beside(), { secret }]);
}

/** Whether somebody else has a book of their own on this phone too. */
export const isShared = () => beside().length > 0;

/** "Not you?": the next one's book is at "/", with all that is theirs, and whoever's it was waits beside it. */
export function changeOver() {
  const [next, ...others] = beside();
  if (next) isAtTheBook(next, (was) => [...others, ...was]);
}

/** A press in this club leads to the book of whoever this phone is there. Where somebody else has theirs at "/", that one waits beside it from now on, as the first to whom "Not you?" leads back. */
export function openHerBook(link) {
  const { secret } = read(`${PLACE}${link}`), own = keepFor(ALONE).get("secret");
  if (!secret || secret === own) return;
  const hers = beside().find((one) => one.secret === secret) ?? { secret }; // with what she has chosen, where she has read here before
  isAtTheBook(hers, (was) => [...was, ...beside().filter((one) => ![secret, own].includes(one.secret))]);
}

/** `next`, as HERS, has the book at "/". `waiting(was)` gives who waits beside it: `was` is a list of whoever had it, or of nobody. */
function isAtTheBook(next, waiting) {
  const own = keepFor(ALONE);
  const was = Object.fromEntries(HERS.map((name) => [name, own.get(name)]).filter(([, value]) => value !== undefined));
  write(BESIDE, waiting(was.secret ? [was] : []));
  HERS.forEach((name) => own.set(name, next[name]));
}

/** The server knows nobody by the secret that is held for this club: who started it has freed the name. It opened their own book too, and opens nothing now. `kept`: what is held
 * for the club. */
export function isNobody(kept) {
  const own = keepFor(ALONE);
  if (own.get("secret") === kept.get("secret")) forgetHer(own);
  kept.set("secret", undefined);
  kept.set("been", undefined);
}

// What a press in a club puts after "/" when it leads to her own book, which `openHerBook` has put there. No secret, and in no log: a browser keeps what stands after # to itself. A club has the first book, so that one is
// open then, whichever she had open last (`alone/go_on.js`).
export const FROM_CLUB = "#from-club";
export const GO_ON = "#go-on"; // and it goes on at once, in the way she used last, or by ear where she has used none
export const READ_TO_HER = "#read-to-me"; // the same, and by ear whatever she used last
export const SEE_CARDS = "#cards"; // or her cards are what she wants to see

/** Where "Club" leads: to this phone's club, or to where there is an open evening and a club can be started. */
export function clubAddress() {
  const link = clubHere();
  return link === null ? "/club" : `/c/${encodeURIComponent(link)}`;
}

/** This phone's club, if whoever has the book at "/" is somebody in it: two may read here. Else null. */
export function herClub() {
  const link = clubHere();
  return link !== null && keepFor(link).get("secret") === keepFor(ALONE).get("secret") ? link : null;
}

/** What that club is called, as this phone knows it from the club's own page: {name, ours}, where `ours` is the word of one of the app's own. Null where there is none, or no name of it is kept. */
export function nameOfHerClub() {
  const link = herClub(), kept = link === null ? null : keepFor(link);
  return kept?.get("name") ? { name: kept.get("name"), ours: kept.get("ours") ?? null } : null;
}

/** The same for whoever has the book at "/", where the server says that they are in no club any more. */
export function leaveHerClub() {
  const link = herClub();
  if (link !== null) leaveClub(link);
}

const beside = () => [read(BESIDE)].flat().filter((one) => one.secret);

function write(place, what) {
  try {
    localStorage.setItem(place, JSON.stringify(what));
  } catch {
    // This browser keeps nothing: what is held in memory works until the page is closed.
  }
}

function read(place) {
  try {
    return JSON.parse(localStorage.getItem(place)) ?? {};
  } catch {
    return {};
  }
}
