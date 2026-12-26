// Which screen it is. One function for each; the first that fits is drawn.

import { screen as ofACard } from "../cards/screens.js";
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
