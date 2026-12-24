// The pictures: the invitation in its envelope, the book's cover, the woven hem.

import { html } from "./html.js";

const VOICE = [14, 28, 42, 32, 44, 24, 12];

const voice = () =>
  VOICE.map((high, k) => html`<rect x="${146 + 12 * k}" y="${58 - high / 2}" width="6" height="${high}" rx="3" fill="var(--go)" />`);

const SMILE = "M-11 -2q4 4 8 0M3 -2q4 4 8 0M-8 8q8 8 16 0";
const SHOULDERS = "M-46 130V74Q-46 36 0 36Q46 36 46 74V130";

const somebody = (x, colour) => html`<g transform="translate(${x} 62)">
  <circle r="26" fill="${colour}" /><path d="${SHOULDERS}" fill="${colour}" />
  <path d="${SMILE}" fill="none" stroke="var(--picture-ink)" stroke-width="2.6" stroke-linecap="round" /></g>`;

const nobody = (x) => html`<g transform="translate(${x} 62)" fill="none" stroke="var(--paper)" stroke-width="3"
  stroke-dasharray="7 6" stroke-linecap="round"><circle r="26" /><path d="${SHOULDERS}" /></g>`;

const crease = (path) => html`<path d="${path}" stroke="var(--flap)" stroke-width="1.6" opacity="0.55" />`;

/** Who invites waves out of the envelope; beside them stands the guest, or a place kept free. */
export function envelope({ label, inviter, guest = null, colour = "var(--person-1)", creases = [] }) {
  const right = guest === null ? nobody(270) : somebody(270, colour);
  return html`<span class="envelope" role="img" aria-label="${label}">
    <svg aria-hidden="true" viewBox="0 0 354 236">
      <rect x="26" y="8" width="302" height="200" rx="16" fill="var(--brand)" />
      <path d="M78 116L58 78" stroke="var(--go)" stroke-width="15" stroke-linecap="round" />
      <circle cx="55" cy="68" r="11" fill="var(--go)" />
      <path d="M38 62q-3 7 1 14M70 48q-7-7-15-5" fill="none" stroke="var(--paper)" stroke-width="3" stroke-linecap="round" />
      ${somebody(103, "var(--go)")}${right}${voice()}
      <path d="M185 98Q165 86 145 93V126Q165 119 185 131Q205 119 225 126V93Q205 86 185 98zM185 98V131" fill="var(--paper)"
        stroke="var(--picture-ink)" stroke-width="2.6" stroke-linejoin="round" />
      <path d="M12 112L177 190L342 112V224Q342 232 334 232H20Q12 232 12 224Z" fill="var(--paper)" stroke="var(--flap)"
        stroke-width="2" stroke-linejoin="round" />
      ${creases.includes("left") && crease("M14 229L132 169")}${creases.includes("right") && crease("M340 229L222 169")}
      <circle cx="177" cy="186" r="25" fill="var(--seal)" />
      <path d="M177 196.5c-9-6.5-11-11-11-14.3a5.6 5.6 0 0 1 11-2 5.6 5.6 0 0 1 11 2c0 3.3-2 7.8-11 14.3z" fill="var(--paper)" />
    </svg>
    ${inviter && html`<span class="from" aria-hidden="true">${inviter}</span>`}
    ${guest && html`<span class="to" aria-hidden="true">${guest}</span>`}
  </span>`;
}

const TEETH = "M0 28l6-18 6 18z";
const SEEDS = "M0 34.4l2 2.6-2 2.6-2-2.6zM12 34.4l2 2.6-2 2.6-2-2.6z";

const border = (id, width, height) => html`<pattern id="${id}" width="${width}" height="${height}" viewBox="0 0 12 42"
  preserveAspectRatio="none" patternUnits="userSpaceOnUse">
  <rect width="12" height="42" fill="var(--hem)" /><rect width="12" height="2" fill="var(--cover)" />
  <rect y="2" width="12" height="3" fill="var(--gold)" /><path d="${TEETH}" fill="var(--gold)" />
  <rect y="30" width="12" height="3" fill="var(--gold)" /><path d="${SEEDS}" fill="var(--pale-gold)" /></pattern>`;

export const hem = () => html`<svg class="hem" aria-hidden="true"><defs>${border("hem", 4.6, 16)}</defs>
  <rect width="100%" height="16" fill="url(#hem)" /></svg>`;

/** The book, with its title in the reader's language. */
export function cover(title, label, size = "") {
  return html`<div class="cover ${size}" role="img" aria-label="${label}">
    <svg aria-hidden="true" viewBox="0 0 120 172" preserveAspectRatio="none"><defs>
      <pattern id="petals" width="20" height="28" y="12" patternUnits="userSpaceOnUse">
        <path d="M0 10.6l2.2 3.4-2.2 3.4-2.2-3.4zM20 10.6l2.2 3.4-2.2 3.4-2.2-3.4zM10 24.6l2.2 3.4-2.2 3.4-2.2-3.4zM10-3.4l2.2 3.4-2.2 3.4-2.2-3.4z"
          fill="var(--gold)" /></pattern>
      <pattern id="foot" width="12" height="42" y="130" patternUnits="userSpaceOnUse">
        <rect y="2" width="12" height="40" fill="var(--hem)" /><rect y="2" width="12" height="3" fill="var(--gold)" />
        <path d="${TEETH}" fill="var(--gold)" /><rect y="30" width="12" height="3" fill="var(--gold)" />
        <path d="${SEEDS}" fill="var(--pale-gold)" /></pattern></defs>
      <rect width="120" height="172" fill="var(--cover)" /><rect y="14" width="120" height="116" fill="url(#petals)" />
      <rect width="120" height="12" fill="var(--hem)" /><rect y="12" width="120" height="2" fill="var(--gold)" />
      <rect y="130" width="120" height="42" fill="url(#foot)" /><rect width="5" height="172" opacity="0.18" /></svg>
    <span class="title" aria-hidden="true">${title.map((row) => html`<span>${row}</span>`)}</span>
  </div>`;
}
