// Which screen of the open evening it is. One function for each; the first that fits is drawn.

import { screen as ofStarting } from "../starting/screens.js";
import { noMicrophone } from "../together/screens/ask.js";
import { count, ended, listening, stopped } from "./screens/book.js";
import { awaited, nobody, overForToday } from "./screens/first.js";
import { talk } from "./screens/talk.js";

export const screen = (evening, say, app) => pick(evening)(evening, say, app);

const aClubOfHerOwn = ({ starting, connection, typing }, say, app) => ofStarting(starting, say, app, { line: connection, typing });

function pick(evening) {
  const { state, visit, place, mic, replaced, starting } = evening;
  if (!state && !visit) return awaited;
  if (!state && starting.step) return aClubOfHerOwn;
  if (!state || replaced || place === "door") return visit?.over && !visit.open ? overForToday : nobody;
  if (place === "ended") return ended;
  if (place === "room" && mic.state === "refused") return noMicrophone;
  if (place === "room") return state.discussion ? talk : count;
  return place === "reading" ? listening : stopped;
}
