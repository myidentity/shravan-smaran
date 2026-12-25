// Which screen it is. One function for each; the first that fits is drawn.

import { html } from "./html.js";
import { answers, speaks, thinks } from "./screens/asking.js";
import { door, herName, languages } from "./screens/door.js";
import { phoneAsks, phoneSaidNo } from "./screens/phone.js";
import { heldBack, reading } from "./screens/reading.js";
import { count, room } from "./screens/room.js";
import { nightEnded } from "./smaran/screens.js";

const DOOR = { door, language: languages, name: herName };
const PHASES = { listening: speaks, thinking: thinks, answer: answers };

export function screen(club, say) {
  if (club.noClub || club.full) return html`<main class="screen nothing"><h1>${say(club.full ? "full" : "no_club")}</h1></main>`;
  if (!club.state) return html`<main class="screen nothing">${club.connection.isDark && html`<h1 class="searching">${say("searching")}</h1>`}</main>`;
  return pick(club)(club, say);
}

function pick(club) {
  const { state, mic, place } = club;
  if (!club.you) return languages;
  if (place === "door") return DOOR[club.step];
  if (place === "ended") return nightEnded;
  if (place === "room" && state.count) return count;
  if (mic.phoneAsks) return phoneAsks;
  if (mic.state === "refused") return phoneSaidNo;
  if (place === "room") return room;
  if (club.asking) return PHASES[club.asking.phase];
  return place === "reading" && club.held ? heldBack : reading;
}
