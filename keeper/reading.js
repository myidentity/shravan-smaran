// What was read: every page of the scan, and beside it, line for line at the same height, what Sarvam read on it. A block and its thin frame on the scan light up together. Under the pages
// stand the lines that were cut from them, where a book was made of this very scan.

import { html } from "/page/js/html.js";
import { fault, job, many, pagesOf, rupees } from "./screens.js";
import { pictureOf } from "./server.js";

const TYPE = '"Tiro Kannada"';
const HIGHEST = 0.84; // of a printed line's height: larger letters would touch those of the line above
const REACHES = 0.035; // of the page's width: so far the letters go into its margin on both sides, to be larger
const measure = document.createElement("canvas").getContext("2d");
const widths = new Map(); // {a line: how wide it is in letters of one pixel}

/** Before the letters have come every width would be that of others. `then`: they are here. */
export function lettersCame(then) {
  const all = ["ಕ", "ক", "क", "க", "క", "ક", "a"].join("");
  document.fonts.load(`400 20px ${TYPE}`, all).then(() => (widths.clear(), then()));
}

function widthOf(line) {
  if (!widths.has(line)) {
    measure.font = `400 100px ${TYPE}, serif`;
    widths.set(line, Math.max(measure.measureText(line).width / 100, 0.1));
  }
  return widths.get(line);
}

// ---- the head of it

export function reading(desk) {
  const { scan } = desk, { reading: read, row, book } = scan;
  return html`<section class="about-it" data-key="about-it"><div class="what"><h1>${row.name}</h1>
    <p class="facts">${row.writer}. ${many(scan.pages, "page")}, read by Sarvam on ${read.read_on}${read.seconds ? `, in ${many(read.seconds, "second")}` : ""}.${read.of > 1 ? ` This is its reading ${read.number} of ${read.of}; ${read.of === 2 ? "the other one is" : "the others are"} kept.` : ""}</p>
    <p class="facts">${many(read.blocks, "block")} were found; ${read.blocks - read.kept} are no text of the book and are left out. <mark>${many(read.unsure, "block")}</mark> of which Sarvam was less than 0.80 sure
      ${read.unsure === 1 ? "is" : "are"} marked with ${read.unsure === 1 ? "its" : "their"} number. What is not marked can be wrong too. Read it beside the scan.</p>
    ${scan.job ? job(desk, again) : again(desk)}${fault(desk)}</div>
    <div class="shelved" data-key="shelved">${book ? onTheShelf(book) : NOT_YET}</div></section>
  <nav class="pages" data-key="pages" aria-label="The pages">${pagesOf(scan).map((page) => html`<button type="button" data-to="page-${page}">${page}</button>`)}${book && html`<button type="button" data-to="lines" class="to-lines">${many(book.cut.lines.length, "line")}</button>`}</nav>
  ${pagesOf(scan).map((page) => spread(scan, page, read.pages.find((one) => one.page === page)))}
  ${book && cut(book)}`;
}

const again = (desk) => html`<p class="aside"><button type="button" class="in-words" data-press="read" ${desk.busy ? html`disabled` : ""}>Read it again (${rupees(desk.scan.rupees)})</button>
  <button type="button" class="in-words" data-press="another">Bring another book</button></p>`;

const onTheShelf = ({ name, opens }) => html`<p>This is the scan of “${name}”.</p><h2>It stands on the shelf.</h2>${opens ? html`<a class="main" href="${opens}">Open the book</a>`
  : html`<p class="note">On this machine it cannot be opened: its sound is not here.</p>`}`;

const NOT_YET = html`<h2>Not on the shelf yet.</h2><p>No press makes a book of it. It still needs somebody who</p><ul>
  <li>opens the pages that you named for its rights: no code has read them,</li>
  <li>reads the text beside the scan, and looks where a word seems wrong,</li>
  <li>says where the part begins and ends, and at which line’s end a word goes on,</li>
  <li>writes what the app has to know of it: its names, who speaks, what may not be told too early,</li>
  <li>runs the commands that make its lines, its translation and its sound, and starts the app anew.</li></ul>`;

// ---- a page and what was read on it, as an open book

const share = (part) => `${(part * 100).toFixed(3)}%`;

function spread(scan, page, read) {
  const shape = read?.shape ?? 0.647;
  return html`<section class="spread" id="page-${page}" data-key="page-${page}" style="--shape: ${shape.toFixed(4)}" aria-label="Page ${page}">
    <div class="scan"><img src="${pictureOf(scan.scan, page)}" alt="The scan of page ${page}" loading="lazy" decoding="async">${read?.blocks.map(frame)}</div>
    <div class="letters">${read ? letters(read, scan.row.language) : html`<p class="nothing">Sarvam gave no text for this page.</p>`}</div></section>`;
}

const kindOf = ({ left_out, unsure }) => (left_out ? "left-out" : unsure ? "unsure" : "");

const frame = ({ id, box: [left, top, right, bottom], ...block }) => html`<i class="frame ${kindOf(block)}" data-block="${id}"
  style="left: ${share(left)}; top: ${share(top)}; width: ${share(right - left)}; height: ${share(bottom - top)}">${block.unsure && html`<b>${block.sure}</b>`}</i>`;

/** The letters of a page have one size, as in the print: so large that nine of ten lines of its paragraphs keep to their width. The few that are longer are drawn together a little. All
 * sizes are hundredths of the page's width. */
function letters({ blocks, shape }, language) {
  const its = blocks.map((block) => sizes(block, shape)), paragraphs = its.filter(({ lines, block }) => lines.length > 1 && !block.left_out);
  const each = (paragraphs.length ? paragraphs : its).flatMap(({ lines, wide }) => lines.map((line) => wide / widthOf(line))).sort((a, b) => a - b);
  const usual = Math.min(each[Math.floor(each.length / 10)], ...paragraphs.map(({ high }) => high * HIGHEST));
  return its.map((one) => blockOf(one, one.block.kind === "headline" ? Infinity : usual, language));
}

function sizes(block, shape) {
  const [left, top, right, bottom] = block.box, lines = block.text.split("\n");
  return { block, lines, high: ((bottom - top) * 100) / shape / lines.length, wide: (right - left + 2 * REACHES) * 100 };
}

function blockOf({ block, lines, high, wide }, usual, language) {
  const [left, top, right] = block.box, isOne = lines.length === 1;
  const size = Math.min(usual, high * HIGHEST, isOne ? wide / widthOf(lines[0]) : Infinity);
  const side = block.left_out && left > 0.5 ? `right: ${share(1 - right - REACHES)}` : `left: ${share(left - REACHES)}`;
  return html`<div class="block ${kindOf(block)}${isOne ? " one-line" : ""}" data-block="${block.id}" data-key="${block.id}" tabindex="0"
    style="${side}; top: ${share(top)}; width: ${share(wide / 100)}; --high: ${high.toFixed(3)}; --size: ${size.toFixed(3)}">
    <p lang="${language}" class="own">${lines.map((line, k) => lineOf(line, wide / size, k < lines.length - 1))}</p>${note(block)}</div>`;
}

/** `room`: how many letters' heights it may be wide. A full line goes from edge to edge, as it was printed. */
function lineOf(line, room, isFull) {
  const drawn = room / widthOf(line);
  return html`<span class="line${isFull ? " filled" : ""}" ${drawn < 1 && html`style="transform: scaleX(${drawn.toFixed(3)})"`}>${line} </span>`;
}

const note = ({ left_out, unsure, kind, sure }) => (left_out ? html`<small>Left out: ${kind}</small>` : unsure && html`<b class="sure">${sure}</b>`);

/** Whatever stands under the pointer, or has the focus, and its other half. */
export function light(app, target) {
  const name = target.closest?.("[data-block]")?.dataset.block;
  for (const one of app.querySelectorAll("[data-block].both")) if (one.dataset.block !== name) one.classList.remove("both");
  if (name) for (const one of app.querySelectorAll(`[data-block="${name}"]`)) one.classList.add("both");
}

let watched = { first: null, here: null, eye: null };

/** The number of the page that is looked at is underlined, also after the screen was drawn anew. */
export function followPages(app) {
  const mark = () => app.querySelectorAll(".pages button").forEach((one) => one.classList.toggle("here", one.dataset.to === watched.here));
  const first = app.querySelector(".spread");
  if (watched.first === first) return mark();
  watched.eye?.disconnect();
  watched = { first, here: first?.id, eye: null };
  mark();
  if (!first) return;
  watched.eye = new IntersectionObserver((seen) => seen.filter((one) => one.isIntersecting).forEach(({ target }) => ((watched.here = target.id), mark())), { rootMargin: "-45% 0px -50%" });
  app.querySelectorAll(".spread, .cut").forEach((one) => watched.eye.observe(one));
}

// ---- the lines that were cut from it

const cut = ({ cut: its, minutes }) => html`<section class="cut" id="lines" data-key="lines"><h1>“${its.called}”</h1>
  <p class="facts">${many(its.lines.length, "line")} from the first ${many(its.pages, "page")}${minutes && `, ${minutes} of listening in Kannada`}. They were cut by a table that an AI wrote, looking at the scan and at the same pages as people
    had typed them. No reader of Kannada has read it.</p>
  <div class="two"><ol class="lines">${its.lines.map(({ number, text, block }) => html`<li data-block="${block}" data-key="${number}"><button type="button" data-to="page-${block.match(/\d+/)[0]}" title="To its page">${number}</button><span lang="kn" class="own">${text}</span></li>`)}</ol>
  <div class="table"><h2>Put right: ${its.put_right.length}</h2><dl>${its.put_right.map(({ block, read, stands, whose, why }) => html`<div data-block="${block}"><dt lang="kn" class="own"><s>${read}</s> ${stands}</dt>
    <dd>${whose === "Sarvam's" ? "Sarvam’s slip" : "The printer’s slip"}: ${why}.</dd></div>`)}</dl>
  <h2>Joined over a line’s end: ${its.joined.length}</h2><p>The printing breaks a word where a line is full, and puts no hyphen.</p><p lang="kn" class="own joined">${its.joined.map(({ block, word }) => html`<span data-block="${block}">${word} </span>`)}</p>
  <h2>Left out by hand: ${Object.keys(its.left_out).length}</h2><p>${Object.values(its.left_out).join(", ")}.</p></div></div></section>`;
