// The way in, one screen: who invites and to which club, a language, a name, one press. And what stands there when there is no way in: then the
// book can still be read alone.

import { html } from "../../html.js";
import { draw } from "../../alone/parts.js";
import { places } from "../../cards/foot.js";
import { button, crown, field, foot, frame, isDark, notice, seeking } from "../../alone/screens/frame.js";
import { NAMES } from "../../languages.js";
import { crowd, figure, keeper, keptPlace } from "../figures.js";
import { when } from "../hour.js";
import { nameOf, tilt } from "../people.js";
import { wrong } from "../reader.js";
import { stands, wholeMinutes } from "./parts.js";

const LONG = 34; // letters of a headline: more than this is set smaller
const WORDY = 40; // letters of the two names: with more than this the tree hangs so low that the hour has no room under it

const asLine = (club) => ({ notice: wrong(club), server: club.connection });

function appName(club, say, app) {
  const [one, two] = app.split(" ");
  const means = (key) => club.language === "en" && html`&#32;<i>${say(key)}</i>`;
  return html`<p class="name"><span>${one}</span>${means("listen_means")}<br><span>${two}</span>${means("remember_means")}</p>`;
}

const languages = (club, say) => html`<div class="choice" role="group" aria-label="${say("label.languages")}" data-key="languages">${club.languages.map((code) =>
  html`<button type="button" data-key="${code}" data-press="language" data-value="${code}" aria-pressed="${String(code === club.language)}"><span class="own" lang="${code}">${NAMES[code]}</span></button>`)}</div>`;

export const row = (club, say, app) => html`${appName(club, say, app)}${languages(club, say)}`;

/** `under` stands small under the headline. */
const head = (sentence, under, kind) => html`${draw("leaves")}<div class="promise-box" data-key="head"><h1 class="promise ${sentence.length > LONG && "long-name"}">${sentence}</h1><p class="${kind}">${under}</p></div>`;

/** Whose address this is, and whether they have been here before. */
function headline(club, say) {
  const { club: { name, inviter } } = club.state;
  if (club.isInviter && !club.you) return head(name, say("your_club"), "place");
  if (club.isKnown && club.you?.name) return head(say("welcome_back", { name: club.you.name }), name, "place");
  return head(club.isInviter ? name : say("invited", { name: nameOf(inviter, say) }), club.isInviter ? say("your_club") : name, "place");
}

export function wayIn(club, say, app) {
  const { state, hour, you } = club;
  const asksName = !club.isKnown && !club.isInviter;
  const named = club.name.trim() !== "";
  const hangs = (state.club.name + state.club.inviter.name).length <= WORDY && !club.typing;
  return frame({
    kind: ["door", named && "named", club.typing && "typed"].filter(Boolean).join(" "),
    crown: crown({ voice: "open", still: true, row: row(club, say, app), more: !club.typing && headline(club, say) }),
    field: field(html`${draw("view")}${hour && hangs && html`<p class="plank" data-key="hour"><b>${when(say, hour)}</b></p>`}`, hour && hangs ? "timed" : ""),
    wall: html`${!state.inside && !club.typing && stands(say, "--wide:min(116px, 14.5dvh);right:26px")}
      <ul class="bench ${!asksName && "even-seats"}" data-key="bench">${asksName ? kept(say) : mine(you ?? { colour: 0 }, say)}${beside(club, say)}</ul>
      ${!club.typing && theBook(club, say, !hangs && hour)}${notice(asLine(club), say)}${foot(button({ press: "come_in", word: say("come_in"), kind: "main" }))}`,
    tabs: Boolean(you) && club.isKnown && places(club.cards, say, "club"),
  });
}

/** The field is empty until they type; whoever leaves it so is a guest. */
const kept = (say) => html`<li data-key="mine">${keptPlace()}<input id="name" class="your-name" type="text" maxlength="40" autocomplete="given-name" enterkeyhint="go" aria-label="${
  say("your_name")}" placeholder="${say("your_name")}"></li>`;

const mine = ({ colour }, say) => html`<li data-key="mine" style="${tilt(0)}">${figure(colour)}<b><span class="its-name">${say("you")}</span></b></li>`;

/** Who invites keeps the place beside theirs, once anybody is there. Who exactly is there, a door is not told. */
function beside({ state, isInviter }, say) {
  if (!state.inside) return html`<li class="first" data-key="nobody">${say("nobody_yet")}</li>`;
  return !isInviter && html`<li data-key="keeper" style="${tilt(1)}">${keeper()}<b><span class="its-name">${nameOf(state.club.inviter, say)}</span></b></li>`;
}

const theBook = (club, say, hour = null) => html`<div class="this-book" data-key="book">${draw("cover")}<p><b>${say("book")}</b><span>${say("writer")}</span><br><span data-key="minutes">${
  wholeMinutes(club.night, say)}</span>${hour && html`<span data-key="hour">${when(say, hour)}</span>`}</p></div>`;

/** The server has not said yet which club this is. */
export const awaited = (club, say, app) => frame({
  kind: "door awaited",
  crown: crown({ voice: "open", still: true, row: appName(club, say, app) }),
  field: field(draw("view")),
  wall: html`<p class="meta" data-key="meta">${isDark(asLine(club)) && seeking(say)}</p>`,
});

const readAlone = (say) => foot(button({ press: "read_alone", sign: "book", word: say("read_alone"), kind: "main" }));

export function noSuchClub(club, say, app) {
  const [sentence, more] = say("no_club");
  return frame({
    kind: "door nowhere",
    crown: crown({ voice: "open", still: true, row: row(club, say, app), more: head(sentence, more) }),
    field: field(draw("view", "boy")),
    wall: html`${stands(say, "--wide:min(140px, 19dvh);right:auto;left:44px;rotate:-5deg")}${theBook(club, say)}${readAlone(say)}`,
  });
}

export function full(club, say, app) {
  const [sentence, more] = say("full");
  return frame({
    kind: "door full",
    crown: crown({ voice: "open", still: true, row: row(club, say, app), more: head(sentence, more) }),
    field: field(draw("view")),
    wall: html`${crowd()}${theBook(club, say)}${readAlone(say)}`,
  });
}
