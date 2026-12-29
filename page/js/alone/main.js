// The beginning, for whoever opens the bare address: the drawing of the page, and what the page listens to.

import { stillNoAnswer } from "../asking.js";
import { hearBackKey } from "../back_key.js";
import { leadsToHelp, stopsForHelp } from "../help.js";
import { appeared, pressed, tooEarly } from "../guard.js";
import { colourBar } from "../bar.js";
import { hearsHolds } from "../hold.js";
import { put } from "../html.js";
import { inThisLanguage } from "../clubs/ours.js";
import { clubHere, keepFor, nameOfHerClub } from "../keep.js";
import { room } from "../keyboard.js";
import { mayGo, offered, phoneLanguage } from "../languages.js";
import { hearKept } from "../kept/presses.js";
import { loadsAnew } from "../made.js";
import { pictures } from "../pictures.js";
import { keepsShelf } from "../shelf/page.js";
import { hasWords, loadWords, speaker } from "../words.js";
import { keepsPiece } from "./aside.js";
import { Controls } from "./controls.js";
import { Eyes } from "./eyes.js";
import { clear, fit, forget } from "./fits.js";
import { goesOnAtOnce } from "./go_on.js";
import { Reader } from "./model.js";
import { opensItsBook } from "./opens.js";
import { onThePage } from "./on_page.js";
import { fetchPlates } from "./plates.js";
import { PRESSES } from "./presses.js";
import { partName } from "./screens/frame.js";
import { runsOn } from "./screens/question.js";
import { helpedBy, lostAt, screen } from "./view.js";

const LOOK = 250; // milliseconds between two looks at the clock
const app = document.getElementById("app");

/** A long random word: which page this is among the pages of one person. */
const newPage = () => [...crypto.getRandomValues(new Uint8Array(16))].map((byte) => byte.toString(16).padStart(2, "0")).join("");

const reader = new Reader({
  address: `${location.protocol === "https:" ? "wss" : "ws"}://${location.host}/ws`,
  page: newPage(),
  kept: keepFor("/"),
  language: phoneLanguage(offered()),
  draw: () => draw(),
});
pictures.changed = () => draw();
const eyes = new Eyes((moves) => reader.sees(eyes.seen(), moves));
const controls = new Controls((names) => {
  const button = names.map((name) => app.querySelector(`button[data-press="${name}"]:not([data-value])`)).find(Boolean);
  if (button) run(button);
});

const goOnAtOnce = goesOnAtOnce(reader);

let running = false; // a press of hers is being carried out: what appears now is asked for
let first = true; // she has just opened the page, and that is asked for too

function draw() {
  const code = reader.language;
  if (!hasWords(code)) return void loadWords(code).then(draw, () => setTimeout(draw, 1100));
  const words = speaker(code);
  const say = (key, values) => reader.books.word(key, words) ?? words(`alone.${key}`, values);
  say.leadsToClubs = (clubHere() ? ["clubs", "talks"] : ["clubs", "evenings"]).some((place) => mayGo(place, code)); // where "Club" leads her language must be spoken
  say.of = reader.books.open; // whose words those of the book are: null for the first one
  say.cards = (key, values) => words(`cards.${key}`, values);
  say.letters = (key, values) => words(`letters.${key}`, values);
  say.back = (key, values) => words(`back.${key}`, values);
  say.kept = (key, values) => words(`kept.${key}`, values);
  say.shelf = (key, values) => words(`shelf.${key}`, values);
  say.starting = (key, values) => words(`starting.${key}`, values);
  reader.club = nameOfHerClub();
  inThisLanguage((key, values) => words(`clubs.${key}`, values), [reader.club]);
  reader.share.speaks(say, words("app"), code);
  document.documentElement.lang = code;
  document.title = words("app");
  const focused = document.activeElement;
  fit(() => put(app, screen(reader, say, words("app")), (button) => appeared(button, running || first), (wanted) => leadsToHelp(wanted, { part: helpedBy(reader), ask: lostAt(reader) }, code, words)));
  clear(app);
  runsOn(app);
  colourBar(app);
  pictures.ready(reader.night, reader.line);
  const spoken = app.querySelector(".follows");
  if (spoken) spoken.scrollTop = spoken.scrollHeight; // her last words are the ones to see
  if (app.querySelector("button")) first = false;
  if (focused?.matches?.("button") && !focused.isConnected) (app.querySelector("button.main") ?? app.querySelector("[data-head]"))?.focus({ preventScroll: true });
  openText();
  fetchTheirs(app.querySelector(".page"));
  fillField();
  shelfStands();
  pieceStands();
  controls.show(reader.turning.isOn ? "reading" : reader.place, partName(reader, say), say);
  goOnAtOnce();
  layForTheKey();
}

/** The plates of every night that stands on the page. */
function fetchTheirs(article) {
  if (article) for (const { night } of onThePage(reader)) fetchPlates(article, night);
}

/** The page of text, when it has just come, stands at her line. */
function openText() {
  const article = app.querySelector(".page");
  eyes.attend(article);
  if (!article || reader.opening === null || !reader.night) return;
  eyes.open(reader.opening);
  reader.opening = null;
}

let field = null;

/** A field that has just come shows what stands in it already, and the keyboard opens; one that stands there is hers alone. A drawing takes its height
 * away: it is measured again. */
function fillField() {
  const now = app.querySelector("textarea.ask");
  if (now && now !== field) {
    now.value = reader.question.text;
    now.focus({ preventScroll: true });
  }
  if (now) grow(now);
  field = now;
}

/** As high as what stands in it. */
function grow(area) {
  area.style.height = "auto";
  area.style.height = `${area.scrollHeight + area.offsetHeight - area.clientHeight}px`;
}

/** The last line is over, and something is about to come: with any press it does not, nor does what the press was meant for, where that stood on a screen that is over. */
function isTooLate() {
  const { turning, cards } = reader, isOver = turning.isOn && !turning.next;
  turning.stop();
  return cards.isTooLate() || isOver;
}

function run(button) {
  const { press, value } = button.dataset;
  if (isTooLate() && press !== "leave") return void draw();
  pressed(button);
  eyes.rests(); // at a press what stands on the screen counts at once
  if (reader.place !== "door") reader.server.tell("stir");
  reader.talk.rest.stir();
  running = true;
  Object.assign(reader, { notice: null, trouble: false });
  PRESSES[press](reader, value);
  running = false;
}

const layForTheKey = hearBackKey(app, run);
const shelfStands = keepsShelf(app, reader.shelf, run);
const pieceStands = keepsPiece(app);

hearsHolds(app, { down: run, up: () => (reader.talk.letGo(), field?.focus({ preventScroll: true })), isDown: () => reader.talk.isHeld });

app.addEventListener("click", (event) => {
  const button = event.target.closest("button[data-press]");
  if (button && !tooEarly(button) && button.getAttribute("aria-disabled") !== "true") run(button);
});

stopsForHelp(app, run);

app.addEventListener("input", ({ target }) => {
  if (target !== field) return;
  reader.question = { ...reader.question, text: target.value };
  grow(target);
});

app.addEventListener("scroll", ({ target }) => target.matches(".page") && fetchTheirs(target), { capture: true, passive: true });

app.addEventListener("keydown", (event) => {
  if (event.target !== field || event.key !== "Enter" || event.shiftKey || event.isComposing) return;
  event.preventDefault();
  run(app.querySelector('button[data-press="send"]'));
});

// Some screens change with the clock alone.
let shown = "";
setInterval(() => {
  reader.talk.look();
  reader.server.look();
  reader.shelf.look();
  const { question, server } = reader;
  const slow = question?.since > 0 && (stillNoAnswer(question, Date.now()) || question.phase === "sending");
  const now = `${server.isDark} ${slow && Math.floor((Date.now() - question.since) / 1000)}`;
  if (now !== shown) draw();
  shown = now;
}, LOOK);

function resized() {
  room();
  forget();
  draw();
  eyes.settle();
}

addEventListener("resize", resized);
window.visualViewport?.addEventListener("resize", resized);
document.fonts?.addEventListener("loadingdone", resized);
addEventListener("pagehide", () => eyes.rests());
document.addEventListener("visibilitychange", () => {
  if (document.hidden) return eyes.rests();
  eyes.wait();
  reader.server.check();
});
addEventListener("online", () => reader.server.check());

hearKept(app, reader.share);
draw();
loadsAnew(reader.server, reader);
reader.server.open();
opensItsBook(reader);
