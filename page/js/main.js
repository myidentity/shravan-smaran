// The beginning: which club, who, and the drawing of the page.

import { stillNoAnswer } from "./asking.js";
import { Club } from "./club.js";
import { forget } from "./fit.js";
import { appeared, pressed, tooEarly } from "./guard.js";
import { put } from "./html.js";
import { keepFor } from "./keep.js";
import { fontsFor, fontsForNames, phoneLanguage } from "./languages.js";
import { PRESSES } from "./presses.js";
import { band } from "./screens/band.js";
import { screen } from "./view.js";
import { hasWords, loadWords, speaker } from "./words.js";

const LOOK = 250; // milliseconds between two looks at the clock
const app = document.getElementById("app");
const link = decodeURIComponent(location.pathname.split("/").filter(Boolean).at(-1) ?? "");

/** What stands after # in the inviter's own address. It is taken out of the address bar at once. */
function takeInviter() {
  const secret = location.hash.slice(1);
  if (secret) history.replaceState(null, "", location.pathname + location.search);
  return secret || null;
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
club.piece = () => club.night && band(club).k;

let running = false; // a press of hers is being carried out: what appears now is asked for
let first = true; // she has just opened the page, and that is asked for too

function draw() {
  const code = language();
  if (!hasWords(code)) return void loadWords(code).then(draw, () => setTimeout(draw, 1100));
  document.documentElement.lang = code;
  document.title = speaker(code)("app");
  fonts(code);
  const focused = document.activeElement;
  const asked = running || first || club.busy !== null;
  put(app, screen(club, speaker(code)), (button) => {
    first = false;
    appeared(button, asked);
  });
  if (focused?.matches?.("button") && !focused.isConnected) app.querySelector("button.go")?.focus({ preventScroll: true });
  fillName();
}

let field = null;

/** A field that has just come shows the name that was typed before; one that stands there is hers alone. */
function fillName() {
  const now = document.getElementById("name");
  if (now && now !== field) now.value = club.name;
  field = now;
}

function language() {
  const ready = club.state?.languages.ready ?? [];
  ready.forEach((code) => loadWords(code).catch(() => {}));
  return club.you?.language ?? (club.full && club.chosen ? club.chosen : phoneLanguage(ready));
}

function fonts(code) {
  if (club.state && (!club.you || club.step === "language")) fontsForNames();
  if (club.you || club.full) fontsFor(code);
}

app.addEventListener("click", (event) => {
  const button = event.target.closest("button[data-press]");
  if (!button || tooEarly(button) || button.getAttribute("aria-busy") === "true") return;
  const { press, value } = button.dataset;
  pressed(button);
  club.pressedOn = `${press} ${value ?? null}`;
  running = true;
  if (club.place !== "door") club.pressed();
  PRESSES[press](club, value);
  if (club.place !== "door") club.wake();
  running = false;
});

app.addEventListener("input", (event) => {
  if (event.target.id === "name") club.change({ name: event.target.value });
});

app.addEventListener("keydown", (event) => {
  if (event.target.id === "name" && event.key === "Enter") app.querySelector("button.go").click();
});

// Some screens change with the clock alone.
let hour = null;
let dark = false;
setInterval(() => {
  club.look();
  club.connection.look();
  const passed = hour !== club.hour || dark !== club.connection.isDark;
  hour = club.hour;
  dark = club.connection.isDark;
  const thinking = club.asking?.phase === "thinking" && stillNoAnswer(club.asking, Date.now());
  if (passed || thinking || club.state?.count) draw();
}, LOOK);

addEventListener("resize", () => (forget(), draw()));
document.fonts?.addEventListener("loadingdone", () => (forget(), draw()));
document.addEventListener("visibilitychange", () => document.hidden || club.connection.check());
addEventListener("online", () => club.connection.check());

draw();
club.connection.open();
