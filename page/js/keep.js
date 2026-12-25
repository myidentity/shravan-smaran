// What this browser keeps for one club: the secret that says who it is, and whether it has been inside. Where the
// browser lets nothing be kept (a private window), it is held as long as the page is open.

const PLACE = "club:"; // before a club's link; "/" is the book of whoever reads alone
const ALONE = "/";
const LAST = "last-club"; // the link of the club that was used last on this phone

export function keepFor(link) {
  const place = `${PLACE}${link}`;
  let held = read(place);
  return {
    get: (name) => held[name],
    set(name, value) {
      held = { ...held, [name]: value };
      try {
        localStorage.setItem(place, JSON.stringify(held));
      } catch {
        // Held in memory only: the page works until it is closed.
      }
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

/** This club has just been used: "Club" leads here from now on. */
export function useClub(link) {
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

/** Where "Club" leads: to this phone's club, or to where there is an open evening and a club can be started. */
export function clubAddress() {
  const link = clubHere();
  return link === null ? "/club" : `/c/${encodeURIComponent(link)}`;
}

function read(place) {
  try {
    return JSON.parse(localStorage.getItem(place)) ?? {};
  } catch {
    return {};
  }
}
