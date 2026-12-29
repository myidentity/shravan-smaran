// The beginning, for whoever opens `/club`: who they are, and the drawing of the page.

import { clear, fit, forget } from "../alone/fits.js";
import { colourBar } from "../bar.js";
import { hearBackKey } from "../back_key.js";
import { leadsToHelp, stopsForHelp } from "../help.js";
import { inThisLanguage } from "../clubs/ours.js";
import { appeared, pressed, tooEarly } from "../guard.js";
import { put } from "../html.js";
import { keepFor } from "../keep.js";
import { room } from "../keyboard.js";
import { loadsAnew } from "../made.js";
import { pictures } from "../pictures.js";
import { keepsShelf } from "../shelf/page.js";
import { fitAdded } from "../starting/added.js";
import { fillFields, hearFields } from "../starting/presses.js";
import { keepsTheField } from "../together/talk/field.js";
import { hasWords, loadWords, speaker } from "../words.js";
import { Evening } from "./model.js";
import { PRESSES } from "./presses.js";
import { CLUBS_CAN_BE_STARTED } from "./starts.js";
import { helpedBy, lostAt, screen } from "./view.js";

const LOOK = 250; // milliseconds between two looks at the clock
const app = document.getElementById("app");

/** A long random word: which page this is among the pages of one person. */
const newPage = () => [...crypto.getRandomValues(new Uint8Array(16))].map((byte) => byte.toString(16).padStart(2, "0")).join("");

const evening = new Evening({
  address: `${location.protocol === "https:" ? "wss" : "ws"}://${location.host}/ws`,
  page: newPage(),
  kept: keepFor("/"), // whoever becomes a person here is the one who reads alone there
  startsClubs: CLUBS_CAN_BE_STARTED,
  draw: () => draw(),
});

pictures.changed = () => draw();

let running = false; // a press of hers is being carried out: what appears now is asked for
let first = true; // she has just opened the page, and that is asked for too

function draw() {
  const code = evening.language;
  if (!hasWords(code)) return void loadWords(code).then(draw, () => setTimeout(draw, 1100));
  const words = speaker(code);
  /** What is said here as in a club or to somebody alone stands there only. */
  const own = (key) => key.split(".").reduce((part, name) => part?.[name], words("together")) !== undefined;
  const say = (key, values) => words(`${own(key) ? "together" : "alone"}.${key}`, values);
  say.cards = (key, values) => words(`cards.${key}`, values);
  say.evening = (key, values) => words(`evening.${key}`, values);
  say.starting = (key, values) => words(`starting.${key}`, values);
  say.letters = (key, values) => words(`letters.${key}`, values);
  say.shelf = (key, values) => words(`shelf.${key}`, values);
  say.clubs = (key, values) => words(`clubs.${key}`, values);
  inThisLanguage(say.clubs, [...evening.clubs.stand.clubs, evening.clubs.one, evening.visit?.club]);
  evening.starting.say = say;
  evening.callThem(say.evening("title"), say.evening("names"));
  document.documentElement.lang = code;
  document.title = words("app");
  const focused = document.activeElement;
  fit(() => put(app, screen(evening, say, words("app")), (button) => appeared(button, running || first || evening.busy !== null), (wanted) => leadsToHelp(wanted, { part: helpedBy(evening), ask: lostAt(evening) }, code, words)));
  clear(app);
  colourBar(app);
  pictures.ready(evening.night, evening.state ? evening.line : evening.night?.last);
  const waits = (evening.busy || evening.clubs.isComing) && [...app.querySelectorAll("button[data-press]")].find(({ dataset }) => evening.pressedOn === dataset.press);
  if (waits) waits.setAttribute("aria-busy", "true");
  if (app.querySelector("button")) first = false;
  if (focused?.matches?.("button") && !focused.isConnected) (app.querySelector("[data-head]") ?? app.querySelector("button.main"))?.focus({ preventScroll: true });
  fillFields(app, evening.starting);
  fitAdded(app, say);
  shelfStands();
  fillTheField();
  layForTheKey();
}

hearFields(app, evening.starting);

function run(button) {
  const { press, value } = button.dataset;
  pressed(button);
  evening.pressedOn = press;
  running = true;
  if (evening.place !== "door") evening.pressed();
  PRESSES[press](evening, value);
  if (evening.place !== "door") evening.wake();
  running = false;
}

/** The arrow of the first screen leads to her book, on another page: the key by itself goes back to where she has come from. */
const layForTheKey = hearBackKey(app, run, ({ dataset }) => dataset.press === "back");
const shelfStands = keepsShelf(app, evening.clubs, run);
const fillTheField = keepsTheField(app, evening, run);

app.addEventListener("click", (event) => {
  const button = event.target.closest("button[data-press]");
  if (!button || tooEarly(button) || button.getAttribute("aria-busy") === "true" || button.getAttribute("aria-disabled") === "true") return;
  run(button);
});

stopsForHelp(app, run);

// Some screens change with the clock alone.
let shown = "";
setInterval(() => {
  evening.look();
  evening.connection.look();
  const now = `${evening.connection.isDark}`;
  if (now !== shown || evening.state?.count) draw();
  shown = now;
}, LOOK);

function resized() {
  evening.typing = room();
  forget();
  draw();
}

addEventListener("resize", resized);
window.visualViewport?.addEventListener("resize", resized);
document.fonts?.addEventListener("loadingdone", resized);
document.addEventListener("visibilitychange", () => document.hidden || evening.connection.check());
addEventListener("online", () => evening.connection.check());

draw();
loadsAnew(evening.connection, evening);
evening.connection.open();
