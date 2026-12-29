// Which screen of the open evening it is. One function for each; the first that fits is drawn.

import { screen as theClubs } from "../clubs/screens.js";
import { hears } from "../help.js";
import { screen as ofStarting } from "../starting/screens.js";
import { noMicrophone } from "../together/screens/ask.js";
import { count, ended, listening, stopped } from "./screens/book.js";
import { awaited, nobody, overForToday } from "./screens/first.js";
import { talk } from "./screens/talk.js";

export const screen = (evening, say, app) => pick(evening)(evening, say, app);

const aClubOfHerOwn = ({ starting, connection, typing }, say, app) => ofStarting(starting, say, app, { line: connection, typing });

function pick(evening) {
  const { state, visit, place, mic, replaced, starting, clubs } = evening;
  if (!state && !visit) return awaited;
  if (!state && starting.step) return aClubOfHerOwn;
  const isFirst = !state || replaced || place === "door";
  if (isFirst && visit && clubs.isThere) return theClubs;
  if (isFirst) return visit?.over && !visit.open ? overForToday : nobody;
  if (place === "ended") return ended;
  if (place === "room" && mic.state === "refused") return noMicrophone;
  if (place === "room") return state.discussion ? talk : count;
  return place === "reading" ? listening : stopped;
}

/** The part of the help that speaks of each screen, as in `../alone/view.js`: in the room of the evening there is none. */
export function helpedBy(evening) {
  if (hears(evening.mic, evening.clubs.mic) || (evening.state && evening.place === "room")) return null;
  const screen = pick(evening);
  return screen === awaited ? null : [aClubOfHerOwn, theClubs].includes(screen) ? "club" : "evening";
}

/** What somebody may ask at this moment who does not know their way, as in `../alone/view.js`. */
export function lostAt(evening) {
  const screen = pick(evening);
  if (screen === aClubOfHerOwn) return evening.starting.step === "how" ? "which_way" : null;
  return screen === theClubs && evening.clubs.phase === "refused" ? "how_allow" : null;
}
