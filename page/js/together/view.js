// Which screen it is. One function for each; the first that fits is drawn.

import { screen as ofACard } from "../cards/screens.js";
import { hears } from "../help.js";
import { leaving } from "../leaving/screens.js";
import { letters } from "../letters/read/screens.js";
import { writing } from "../letters/write/screens.js";
import { figure } from "./figures.js";
import { alone, talkOnly } from "./screens/apart.js";
import { ask, noMicrophone } from "./screens/ask.js";
import { listening, stopped } from "./screens/book.js";
import { clubPage } from "./screens/club_page.js";
import { ended } from "./screens/end.js";
import { count, here } from "./screens/here.js";
import { guest } from "./screens/guest.js";
import { awaited, full, noSuchClub, wayIn } from "./screens/way_in.js";
import { talk } from "./talk/screens.js";

const BESIDE_THE_PAGE = { letters, write: writing, leave: leaving }; // `club.aside.what`: a screen of its own in the place of the club's page

const itsCards = (club, say, app) => ofACard(club.cards, say, app, (...how) => figure(club.you.colour, ...how));

export const screen = (club, say, app) => pick(club)(club, say, app);

function pick(club) {
  const { state, place, asking, mic } = club;
  if (club.noClub) return noSuchClub;
  if (club.full) return full;
  if (!state) return awaited;
  if (club.you && club.cards.isOpen) return itsCards;
  if (!club.you && !club.isInviter) return guest;
  if (!club.you || (place === "door" && !club.isKnown)) return wayIn; // who has only chosen a language has not been in, and may still write a name
  if (place === "door") return BESIDE_THE_PAGE[club.aside?.what] ?? clubPage;
  if (place === "ended") return ended;
  if (place === "room" && state.count) return count;
  if (mic.state === "refused") return noMicrophone;
  if (place === "room" && state.club.kind === "apart") return state.discussion ? talkOnly : club.waitsAlone ? alone : here;
  if (place === "room") return state.discussion ? talk : here;
  if (asking) return ask;
  return place === "reading" ? listening : stopped;
}

/** The part of the help that speaks of each screen, as in `../alone/view.js`. */
const HELP = new Map([
  [noSuchClub, "invited"], [full, "invited"], [guest, "invited"], [itsCards, "cards"], [letters, "letters"], [writing, "letters"], [leaving, "club"], [ended, "milestone"], [noMicrophone, "microphone"],
  [listening, "listen"], [stopped, "listen"],
]);

/** In the room of a club the others may be heard at any time: from there a way leads only while nobody else is in it. */
export function helpedBy(club) {
  const screen = pick(club);
  if (hears(club.mic) || screen === count || (club.place === "room" && club.state?.discussion)) return null;
  if (club.place === "room" && !club.cards.isOpen) return club.here.length ? null : "alone";
  if (screen === ask) return club.asking?.note === "failed" ? "trouble" : club.asking?.phase === "answer" ? "ask" : null;
  if (screen === wayIn) return club.isInviter ? "club" : "invited";
  if (screen === clubPage) return club.state.club.kind === "letters" ? "letters" : "club";
  return HELP.get(screen);
}

/** What somebody may ask at this moment who does not know their way, as in `../alone/view.js`. */
export function lostAt(club) {
  switch (pick(club)) {
    case guest: return "what_is_this";
    case noSuchClub: case full: return "no_club";
    case noMicrophone: return "how_allow";
    case here: case alone: return club.state.over ? "nobody_came" : "nobody";
    case writing: return "take_back";
    default: return null;
  }
}
