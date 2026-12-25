// Which screen it is. One function for each; the first that fits is drawn.

import { screen as ofACard } from "../cards/screens.js";
import { figure } from "./figures.js";
import { ask, noMicrophone } from "./screens/ask.js";
import { listening, stopped } from "./screens/book.js";
import { ended } from "./screens/end.js";
import { count, here } from "./screens/here.js";
import { guest } from "./screens/guest.js";
import { awaited, full, noSuchClub, wayIn } from "./screens/way_in.js";
import { talk } from "./talk/screens.js";

const itsCards = (club, say, app) => ofACard(club.cards, say, app, (...how) => figure(club.you.colour, ...how));

export const screen = (club, say, app) => pick(club)(club, say, app);

function pick(club) {
  const { state, place, asking, mic } = club;
  if (club.noClub) return noSuchClub;
  if (club.full) return full;
  if (!state) return awaited;
  if (club.you && club.cards.isOpen) return itsCards;
  if (!club.you && !club.isInviter) return guest;
  if (!club.you || place === "door") return wayIn;
  if (place === "ended") return ended;
  if (place === "room" && state.count) return count;
  if (mic.state === "refused") return noMicrophone;
  if (place === "room") return state.discussion ? talk : here;
  if (asking) return ask;
  return place === "reading" ? listening : stopped;
}
