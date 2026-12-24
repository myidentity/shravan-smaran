// The way in: which language, the door, the name.

import { html } from "../html.js";
import { inPhoneOrder, NAMES } from "../languages.js";
import { cover, envelope, hem } from "../pictures.js";
import { sign } from "../signs.js";
import { button, colourOf, foot, nameOf } from "./parts.js";

const LARGE = { icon: "speaker", size: 36 };

export function languages(club, say) {
  const { ready, not_yet } = club.state.languages;
  const inviter = nameOf(club.state.club.inviter, say);
  const missing = not_yet.map((code) => NAMES[code] ?? code);
  return html`<main class="screen languages">
    <header class="head"><h1>${envelope({ label: say("label.waiting", { name: inviter }), inviter, creases: ["right"] })}</h1></header>
    ${hem()}
    <div class="tiles" role="group" aria-label="${say("label.languages")}">
      ${inPhoneOrder(ready).map((code) => tile(club, code))}</div>
    <p class="not-yet" data-key="not-yet">${missing.length > 0 && html`<span role="img"
      aria-label="${say("label.not_yet", { languages: missing.join(", ") })}">${sign("not_recorded", 24)}
      <span aria-hidden="true">${missing.join(" · ")}</span></span>`}</p>
    <p class="trouble low" role="status">${club.trouble && say("did_not_work")}</p>
  </main>`;
}

const tile = (club, code) => html`<div class="tile" lang="${code}" data-key="${code}">
  ${button(club, { ...LARGE, press: "language", value: code, word: NAMES[code] ?? code })}</div>`;

export function door(club, say) {
  const { inviter, name } = club.state.club;
  const who = nameOf(inviter, say);
  const sentence = club.you?.inviter ? name : say("invited", { name: who });
  return html`<main class="screen door">
    <header class="head"><div class="bar"><p class="app">${say("app")}</p>${button(club, {
      press: "open_languages", icon: "globe", kind: "small", word: say("language"), label: say("label.change_language"),
    })}</div><h1>${sentence}</h1></header>
    ${hem()}
    <div class="inside">
      <div class="frame">${envelope({ label: club.you?.inviter ? who : say("label.waiting", { name: who }), inviter: who, creases: ["right"] })}</div>
      <div class="beside">${cover(say("book"), say("label.book"))}
        ${club.state.inside ? somebodyIsHere(club, say) : nobodyIsHere(club, say)}</div>
    </div>
    ${foot(club, say, button(club, { press: "come_in", icon: "come_in", word: say("come_in"), kind: "go" }))}
  </main>`;
}

export const minutes = (n, say) => (n === 1 ? say("minute") : say("minutes", { n }));

function somebodyIsHere(club, say) {
  const { hour, night } = club;
  return html`<div class="facts" data-key="here">
    <p class="fact">${hour && html`<span class="sign">${sign("clock", 31)}</span><span>${say("tonight", { hour })}</span>`}</p>
    <p class="fact">${night && html`<span class="sign">${sign("hourglass", 31)}</span>
      <span>${minutes(night.minutes(), say)}</span>`}</p></div>`;
}

const EMPTY = "M2 74V62Q2 40 32 40Q62 40 62 62V74M32 36a17 17 0 1 0 0-34 17 17 0 0 0 0 34z";

function nobodyIsHere(club, say) {
  const { hour } = club;
  return html`<div class="facts" data-key="nobody"><p class="when">${hour && say("come_tonight", { hour })}</p>
    <div class="empty" role="img" aria-label="${say("label.empty_place")}">
      <svg aria-hidden="true" width="64" height="75" viewBox="0 0 64 75" fill="none" stroke="var(--edge)" stroke-width="2"
        stroke-dasharray="4.5 4" stroke-linecap="round"><path d="${EMPTY}" /></svg>
      ${hour && html`<span class="sign">${sign("clock", 44)}</span>`}</div></div>`;
}

export function herName(club, say) {
  const inviter = nameOf(club.state.club.inviter, say);
  const name = club.name.trim() || say("guest");
  const colour = `var(--person-${colourOf(club.you)})`;
  return html`<main class="screen name">
    <div class="bar">${button(club, { press: "back", icon: "back", kind: "small", label: say("label.back") })}</div>
    <div class="inside">
      <label for="name"><h1>${say("your_name")}</h1></label>
      <input id="name" type="text" placeholder="${say("guest")}" autocomplete="given-name" maxlength="40" enterkeyhint="go">
      <div class="shown">${envelope({ label: `${inviter}, ${name}`, inviter, guest: name, colour })}</div>
    </div>
    ${foot(club, say, button(club, { press: "give_name", icon: "come_in", word: say("come_in"), kind: "go" }))}
  </main>`;
}
