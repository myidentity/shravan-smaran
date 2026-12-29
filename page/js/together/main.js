// The beginning, for whoever opens a club's link: which club, who, and the drawing of the page.

import { clear, fit, forget } from "../alone/fits.js";
import { runsOn } from "../alone/screens/question.js";
import { stillNoAnswer } from "../asking.js";
import { Club } from "../club.js";
import { inThisLanguage } from "../clubs/ours.js";
import { hearBackKey } from "../back_key.js";
import { appeared, pressed, tooEarly } from "../guard.js";
import { colourBar } from "../bar.js";
import { leadsToHelp, stopsForHelp } from "../help.js";
import { put } from "../html.js";
import { forgetClub, FROM_CLUB, isNobody, keepFor, leaveClub, openHerBook, useClub } from "../keep.js";
import { room } from "../keyboard.js";
import { comesForLetters, keepsForHerBook, opensThem } from "../letters/read/her_book.js";
import { holdsStill } from "../letters/read/still.js";
import { thatWaitLong } from "../letters/read/waits.js";
import { loadsAnew } from "../made.js";
import { pictures } from "../pictures.js";
import { hasWords, loadWords, speaker } from "../words.js";
import { Door } from "./door.js";
import { meets } from "./hour.js";
import { PRESSES } from "./presses.js";
import { measuresTheLine } from "./talk/across.js";
import { keepsTheField } from "./talk/field.js";
import { helpedBy, lostAt, screen } from "./view.js";

const BLOCKS = ["together", "club_page"]; // of the words
const LOOK = 250; // milliseconds between two looks at the clock
const app = document.getElementById("app");
const link = decodeURIComponent(location.pathname.split("/").filter(Boolean).at(-1) ?? "");

const forLetters = comesForLetters();

/** What stands after # in the inviter's own address. It is taken out of the address bar at once. */
function takeInviter() {
  const secret = location.hash.slice(1);
  if (secret) history.replaceState(null, "", location.pathname + location.search);
  return forLetters ? null : secret || null;
}

/** A long random word: which page this is among the pages of one person. */
const newPage = () => [...crypto.getRandomValues(new Uint8Array(16))].map((byte) => byte.toString(16).padStart(2, "0")).join("");

const club = new Club({
  address: `${location.protocol === "https:" ? "wss" : "ws"}://${location.host}/ws`,
  link,
  page: newPage(),
  inviter: takeInviter(),
  kept: keepFor(link),
  draw: () => draw(),
});

club.door = new Door(club, link);
club.leaving = () => (openHerBook(link), leaveClub(link), location.assign(`/${FROM_CLUB}`));
pictures.changed = () => draw();
const opensLetters = opensThem(club, forLetters, PRESSES);

/** This phone's club, from now on. Its name and her figure there are kept too: the door of another one says them. */
function isUsed() {
  useClub(link);
  club.kept.set("name", club.state.club.name);
  club.kept.set("ours", club.state.club.ours ?? undefined);
  club.kept.set("colour", club.you.colour);
  return true;
}

let running = false; // a press of hers is being carried out: what appears now is asked for
let used = false; // this phone knows that this club was the last one it used
let first = true; // she has just opened the page, and that is asked for too

function draw() {
  const code = club.language;
  club.languages.forEach((one) => loadWords(one).catch(() => {})); // whoever chooses another one does not wait for it
  if (!hasWords(code)) return void loadWords(code).then(draw, () => setTimeout(draw, 1100));
  const words = speaker(code);
  /** The club's own words, then those of its page; what is said in the same way to somebody alone stands there only. */
  const has = (block, key) => key.split(".").reduce((part, name) => part?.[name], words(block)) !== undefined;
  const say = (key, values) => words(`${BLOCKS.find((block) => has(block, key)) ?? "alone"}.${key}`, values);
  say.cards = (key, values) => words(`cards.${key}`, values);
  say.starting = (key, values) => words(`starting.${key}`, values);
  say.letters = (key, values) => words(`letters.${key}`, values);
  say.leaving = (key, values) => words(`leaving.${key}`, values);
  say.clubs = (key, values) => words(`clubs.${key}`, values);
  say.open_club = (key, values) => words(`open_club.${key}`, values);
  inThisLanguage(say.clubs, [club.state?.club, club.door?.other]);
  if (club.you && !used && club.kept.get("secret")) used = isUsed();
  if (club.state && !club.you && club.kept.get("been")) isNobody(club.kept), (used = false);
  if (club.noClub) forgetClub(link);
  document.documentElement.lang = code;
  document.title = words("app");
  const focused = document.activeElement;
  const still = holdsStill(app);
  fit(() => {
    put(app, screen(club, say, words("app")), (button) => appeared(button, running || first || club.busy !== null), (wanted) => leadsToHelp(wanted, { part: helpedBy(club), ask: lostAt(club) }, code, words));
    measuresTheLine(app);
  });
  still(club);
  clear(app);
  runsOn(app);
  colourBar(app);
  pictures.ready(club.state && club.night, club.line);
  const waits = club.busy && [...app.querySelectorAll("button[data-press]")].find(({ dataset }) => club.pressedOn === `${dataset.press} ${dataset.value ?? null}`);
  if (waits) waits.setAttribute("aria-busy", "true");
  const spoken = app.querySelector(".follows");
  if (spoken) spoken.scrollTop = spoken.scrollHeight; // their last words are the ones to see
  if (app.querySelector("button")) first = false;
  if (focused?.matches?.("button") && !focused.isConnected) (app.querySelector("button.main") ?? app.querySelector("[data-head]"))?.focus({ preventScroll: true });
  fillName();
  fillTheField();
  keepsForHerBook(club);
  opensLetters();
  const hour = document.getElementById("hour"); // the phone's own list keeps what was chosen in it, whatever has been pressed beside it since
  if (hour) hour.value = String(club.aside.half_hour);
  layForTheKey();
}

let field = null;

/** A field that has just come shows the name that was typed before; one that stands there is theirs alone. */
function fillName() {
  const now = document.getElementById("name");
  if (now && now !== field) now.value = club.name;
  field = now;
}

function run(button) {
  const { press, value } = button.dataset;
  pressed(button);
  club.pressedOn = `${press} ${value ?? null}`;
  running = true;
  if (club.place !== "door") club.pressed();
  PRESSES[press](club, value);
  if (club.place !== "door") club.wake();
  running = false;
}

const layForTheKey = hearBackKey(app, run);
const fillTheField = keepsTheField(app, club, run);

app.addEventListener("click", (event) => {
  const button = event.target.closest("button[data-press]");
  if (!button || tooEarly(button) || button.getAttribute("aria-busy") === "true" || button.getAttribute("aria-disabled") === "true") return;
  run(button);
});

stopsForHelp(app, run);

app.addEventListener("input", (event) => {
  if (event.target.id === "name") club.change({ name: event.target.value });
  if (event.target.id === "letter") club.letters.write(event.target.value); // nothing is drawn anew: the field is hers while she types
});

app.addEventListener("change", (event) => {
  if (event.target.id === "hour") PRESSES.at_hour(club, event.target.value);
});

app.addEventListener("keydown", (event) => {
  if (event.target.id === "name" && event.key === "Enter") app.querySelector("button.main").click();
});

// Some screens change with the clock alone.
let shown = "";
setInterval(() => {
  club.look();
  club.connection.look();
  const { state, asking } = club;
  const invited = Math.ceil(Math.max(0, club.left(state?.discussion?.invited_ms ?? 0)) / 1000) > 0;
  const now = `${state && meets(club)?.meeting} ${club.connection.isDark} ${invited} ${thatWaitLong(club)}`;
  if (now !== shown || state?.count || (asking?.phase === "thinking" && stillNoAnswer(asking, Date.now()))) draw();
  shown = now;
}, LOOK);

function resized() {
  club.typing = room() && document.activeElement?.id === "name";
  forget();
  draw();
}

addEventListener("resize", resized);
window.visualViewport?.addEventListener("resize", resized);
document.fonts?.addEventListener("loadingdone", resized);
document.addEventListener("visibilitychange", () => document.hidden || club.connection.check());
addEventListener("online", () => club.connection.check());

draw();
loadsAnew(club.connection, club);
club.connection.open();
