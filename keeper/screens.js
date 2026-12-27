// The steps before anything is read: whose book it is and why it is free, the file, the price, and what is true while Sarvam reads. In English alone: the page is for one person.

import { html } from "/page/js/html.js";
import { reading } from "./reading.js";
import { pictureOf } from "./server.js";

const MIB = 2 ** 20;
export const MOST_BYTES = 100 * MIB;
export const TOO_LARGE = "This file is larger than 100 MiB. Bring the book in parts.";
const STEPS = { rights: "Its rights", file: "Its scan", price: "The price", read: "What was read" };
const LANGUAGES = { kn: "Kannada", mr: "Marathi", bn: "Bengali", hi: "Hindi", ta: "Tamil", te: "Telugu", gu: "Gujarati", en: "English" };

export const rupees = (sum) => `Rs ${Number.isInteger(sum) ? sum : sum.toFixed(2)}`;
export const many = (count, one, more = `${one}s`) => `${count} ${count === 1 ? one : more}`;

export const fault = (desk) => html`<p class="fault" role="alert" data-key="fault">${desk.fault}</p>`;

export function screen(desk) {
  const screens = { rights, file, price, read: reading };
  return html`${top(desk)}<main class="${desk.step}" data-key="${desk.step}">${screens[desk.step](desk)}</main>`;
}

const top = ({ step }) => html`<header class="top" data-key="top"><p class="app-name">Shravan Smaran</p><ol class="steps">${Object.entries(STEPS).map(([key, name]) =>
  html`<li data-key="${key}" ${key === step ? html`aria-current="step"` : ""}>${name}</li>`)}</ol></header>`;

// 1. The rights

const field = (name, label, size) => html`<input name="${name}" aria-label="${label}" class="${size}" placeholder="${label}" autocomplete="on" spellcheck="false">`;

const rights = (desk) => html`<h1>Whose book is it, and why is it free?</h1>
  <form autocomplete="on"><p class="slip"><span>“${field("name", "its name", "wide")}” was written by ${field("writer", "its writer", "wide")}, who died in ${field("died", "year", "year")}.</span>
  <span>The page that says so: ${field("died_at", "https://", "address")}</span>
  <span>Its scan lies at ${field("lies_at", "https://", "address")}</span>
  <span>Of its rights the scan’s host says: “<textarea name="rights" aria-label="in the host’s own words" placeholder="in the host’s own words" rows="1" spellcheck="false"></textarea>”</span>
  <span>That stands at ${field("rights_at", "https://", "address")}</span>
  <span>It is printed in <select name="language" aria-label="its language">${Object.entries(LANGUAGES).map(([code, name]) => html`<option value="${code}">${name}</option>`)}</select>.</span></p>
  ${fault(desk)}
  <div class="press"><button class="main" type="submit">Go on to the scan</button>
  <p class="note">A book comes in only if it is free: its writer died in 1965 or earlier, or it is ancient (then write “ancient” for the year). The shelf asks the same of every book.</p></div></form>`;

// 2. The file

const file = (desk) => html`<p class="whose">“${desk.said.name}” by ${desk.said.writer}${desk.said.died.trim().toLowerCase() === "ancient" ? ", ancient" : `, who died in ${desk.said.died}`}.
  <button type="button" class="in-words" data-press="rights">Change this</button></p>
  <h1>Now lay its scan here.</h1>
  <label class="lay-here"><input type="file" accept="application/pdf,.pdf" ${desk.busy ? html`disabled` : ""}>${desk.coming ? coming(desk.coming) : html`<span class="main">Choose the PDF</span>`}
  <span class="limits">One PDF, at most 20 pages and 100 MiB. Bring a longer book in parts.</span></label>
  ${fault(desk)}`;

const inMib = (bytes) => (bytes / MIB).toFixed(1);
const coming = ({ came, of }) => html`<span class="coming" role="status">${came < of ? `It is coming: ${inMib(came)} of ${inMib(of)} MiB` : "It is here. Its pages are being counted."}</span>`;

// 3. The price

const price = (desk) => html`<ol class="its-pages" aria-label="The pages of the scan">${pagesOf(desk.scan).map((page) =>
    html`<li data-key="${page}"><img src="${pictureOf(desk.scan.scan, page)}" alt="Page ${page}" decoding="async"></li>`)}</ol>
  <div class="its-price"><p class="whose">“${desk.scan.row.name}” by ${desk.scan.row.writer}</p>
  <h1>${many(desk.scan.pages, "page")}. Reading ${desk.scan.pages === 1 ? "it" : "them"} costs ${rupees(desk.scan.rupees)}.</h1>
  ${desk.scan.job ? job(desk) : asks(desk, "It goes to Sarvam’s Document AI. Nothing has been sent yet.")}
  ${fault(desk)}<p class="aside"><button type="button" class="in-words" data-press="another">Bring another book</button></p></div>`;

export const pagesOf = (scan) => Array.from({ length: scan.pages }, (_, k) => k + 1);

const asks = (desk, before) => html`<p class="before">${before}</p><button type="button" class="main" data-press="read" ${desk.busy ? html`disabled` : ""}>Let Sarvam read it</button>`;

/** How it stands with the last press: only what Sarvam has said, and the seconds. */
export function job(desk, anew = asks) {
  const { says, under_way, seconds, again } = desk.scan.job;
  if (!under_way) return html`<p class="ended" role="status">${says}</p>${again && anew(desk, `Reading ${desk.scan.pages === 1 ? "it" : "them"} once more costs ${rupees(desk.scan.rupees)} again.`)}`;
  const now = seconds + Math.floor((Date.now() - desk.since) / 1000);
  return html`<div class="waits" role="status" data-key="waits"><svg class="dabs" viewBox="0 0 40 30" aria-hidden="true"><path d="M4 11v8"/><path d="M12 7v16"/><path d="M20 4v22"/><path d="M28 8v14"/><path d="M36 12v6"/></svg><p>${says}<br><b>${many(now, "second")}</b></p></div>`;
}
