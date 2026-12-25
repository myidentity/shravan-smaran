// Which screen it is. One function for each; the first that fits is drawn.

import { ask } from "./screens/ask.js";
import { listening, stopped } from "./screens/book.js";
import { ended } from "./screens/end.js";
import { count, here } from "./screens/here.js";
import { nothing, wayIn } from "./screens/way_in.js";
import { talk } from "./talk/screens.js";

export function screen(club, say, app) {
  if (club.noClub || club.full || !club.state) return nothing(club, say, app);
  return pick(club)(club, say, app);
}

function pick(club) {
  const { state, place, asking } = club;
  if (!club.you || place === "door") return wayIn;
  if (place === "ended") return ended;
  if (place === "room") return state.count ? count : state.discussion ? talk : here;
  if (asking || club.mic.purpose === "ask") return ask;
  return place === "reading" ? listening : stopped;
}
