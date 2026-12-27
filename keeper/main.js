// The keeper's page: what is true of it now, and what each press does. What stands on the screen is drawn from `desk` alone (`screens.js`, `reading.js`).
// The address holds the scan that is open (`#50d8abf351c0`), so that a page that is loaded again, or gone back to, shows the same one.

import { put } from "/page/js/html.js";
import { MOST_BYTES, TOO_LARGE, screen } from "./screens.js";
import { followPages, lettersCame, light } from "./reading.js";
import { bring, jobOf, letRead, sayRights, scanOf } from "./server.js";

const LOOK = 700; // milliseconds between two looks at a job
const app = document.getElementById("desk");

/** `step`: "rights", "file", "price" or "read". `said`: what the keeper said of the book; `row`: the server's word for it. `scan`: all that the server says of the one that is open.
 * `coming`: bytes of a file on its way. `fault`: the last refusal. `since`: when this page heard how many seconds the job has taken. */
const desk = { step: "rights", said: {}, row: null, scan: null, coming: null, fault: null, busy: false, since: 0 };

function draw() {
  put(app, screen(desk));
  document.title = desk.scan ? `${desk.scan.row.name}, the keeper’s page` : "The keeper’s page";
  followPages(app);
}

function change(what) {
  Object.assign(desk, what);
  draw();
}

/** One thing at a time; what is refused is said where the press stands. */
async function doing(what) {
  if (desk.busy) return;
  change({ busy: true, fault: null });
  try {
    await what();
    change({ busy: false });
  } catch (refusal) {
    change({ busy: false, coming: null, fault: refusal.message });
  }
}

const named = () => location.hash.match(/^#([0-9a-f]{12})$/)?.[1] ?? null;

/** The scan of the address, or the first step. */
async function open() {
  const name = named();
  if (!name) return change({ step: "rights", scan: null, fault: null });
  await doing(async () => show(await scanOf(name)));
}

function show(scan) {
  const isNew = desk.scan?.scan !== scan.scan;
  Object.assign(desk, { scan, step: scan.reading ? "read" : "price", since: Date.now() });
  if (isNew) scrollTo(0, 0);
  if (scan.job?.under_way) setTimeout(follow, LOOK, scan.scan);
}

/** While Sarvam reads: what it says, and how many seconds it has been. */
async function follow(name) {
  if (desk.scan?.scan !== name) return;
  try {
    const told = await jobOf(name);
    if (desk.scan?.scan !== name) return;
    if (!told.job?.under_way) return void change(show(await scanOf(name)));
    change({ scan: { ...desk.scan, ...told }, since: Date.now(), fault: null });
  } catch (refusal) {
    if (refusal.isGone) return change({ scan: { ...desk.scan, job: { under_way: false, says: refusal.message, again: false } } }); // nobody can say how it stands
    change({ fault: refusal.message });
  }
  setTimeout(follow, LOOK, name);
}

function take(file) {
  if (!file) return;
  if (file.size > MOST_BYTES) return change({ fault: TOO_LARGE });
  return doing(async () => {
    change({ coming: { came: 0, of: file.size } });
    const { scan } = await bring(file, desk.row, (came) => change({ coming: { came, of: file.size } }));
    desk.coming = null;
    show(await scanOf(scan));
    history.pushState(null, "", `#${scan}`);
  });
}

const PRESSES = {
  rights: () => change({ step: "rights", fault: null }),
  another: () => {
    history.pushState(null, "", location.pathname);
    Object.assign(desk, { said: {}, row: null });
    app.querySelector("form")?.reset();
    return open();
  },
  read: () => doing(async () => {
    const { scan, rupees, after } = desk.scan;
    Object.assign(desk.scan, await letRead(scan, rupees, after));
    if (desk.scan.job?.under_way) setTimeout(follow, LOOK, scan);
    else show(await scanOf(scan));
  }),
};

app.addEventListener("click", ({ target }) => {
  const { press, to } = target.closest("[data-press], [data-to]")?.dataset ?? {};
  if (press) PRESSES[press]();
  if (to) document.getElementById(to).scrollIntoView({ behavior: matchMedia("(prefers-reduced-motion: reduce)").matches ? "auto" : "smooth" });
});

app.addEventListener("submit", (event) => {
  event.preventDefault();
  const said = Object.fromEntries(new FormData(event.target));
  doing(async () => Object.assign(desk, { said, row: (await sayRights(said)).row, step: "file" }));
});

app.addEventListener("change", ({ target }) => {
  if (target.type !== "file") return;
  take(target.files[0]);
  target.value = ""; // the same file can be chosen once more
});

// A file can be laid on the page too, anywhere where one is waited for.
const waitsForAFile = () => desk.step === "file" && !desk.busy;
addEventListener("dragover", (event) => {
  event.preventDefault();
  document.body.classList.toggle("over", waitsForAFile());
});
addEventListener("dragleave", ({ relatedTarget }) => !relatedTarget && document.body.classList.remove("over"));
addEventListener("drop", (event) => {
  event.preventDefault();
  document.body.classList.remove("over");
  if (waitsForAFile()) take(event.dataTransfer.files[0]);
});

for (const way of ["pointerover", "focusin"]) app.addEventListener(way, ({ target }) => light(app, target));
addEventListener("popstate", open);
addEventListener("hashchange", () => named() !== desk.scan?.scan && open());
setInterval(() => desk.scan?.job?.under_way && draw(), 250); // the seconds go on between two looks
lettersCame(() => desk.scan && draw());
draw();
open();
