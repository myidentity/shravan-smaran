// What the evening's screens have in common, beside the stones of `../../alone/screens/frame.js`.

import { html } from "../../html.js";
import { draw } from "../../alone/parts.js";
import { back, button, isDark, minutesLeft, nightOf, notice, onTwoRows, partName, seeking } from "../../alone/screens/frame.js";
import { voiceOf } from "../../alone/screens/sheet.js";
import { asReader } from "../reader.js";

/** The way out on the left, the club's name on the right. */
export const top = (club, say, press = "leave") => html`${button({ press, sign: "back", label: say("label.back"), kind: "round" })}<p class="where" data-key="where">${club.state.club.name}</p>`;

/** The same on the book's sheet, and between them what the voice of the book does: "heard" or "stands". */
export const onPaper = (club, say, voice) => html`${back(say, "leave")}${voiceOf(voice)}<p class="where" data-key="where">${club.state.club.name}</p>`;

export const wholeMinutes = (night, say) => night && (night.minutes() === 1 ? say("minute") : say("minutes", { n: night.minutes() }));

/** A later night by its name and what its part is called; of Night One the part's name says it. */
export function nameOfNight(reader, say) {
  const part = partName(reader, say);
  return (reader.open?.number ?? 1) === 1 ? part : [nightOf(reader, say), part].filter(Boolean).join(" · ");
}

/** The room is in a night that this reader has finished, because somebody there has not: what they are told of it, or null. Nobody is named. */
export const waits = (club, say) => (club.state.night?.waits ? say("not_everybody", { night: nightOf(asReader(club), say) }) : null);

/** The part's name, and what is left of it, or that the connection is being looked for. `whole`: before it begins, the night's name too, and all its minutes. */
export function meta(club, say, { whole = false } = {}) {
  const reader = asReader(club);
  const left = whole ? wholeMinutes(club.night, say) : minutesLeft(reader, say);
  return html`<p class="meta" data-key="meta"><b>${(whole ? nameOfNight : partName)(reader, say)}</b>${isDark(reader) ? seeking(say) : html`<span data-key="left">${left}</span>`}</p>`;
}

/** What is wrong now, above the presses; that the connection is being looked for has its sign. */
export const wrongNow = (club, say) => (!club.trouble && club.connection.isDark
  ? html`<p class="notice" data-key="notice">${seeking(say)}</p>` : notice(asReader(club), say));

/** The day's talking is used up. It takes the place of whatever would open a microphone. */
export const enough = (say) => html`<p class="note" role="status" data-key="enough">${say("enough")}</p>`;

export const stands = (say, style) => html`<div class="stands" style="${style}" role="img" aria-label="${say("label.cover")}" data-key="stands">${
  draw("standing", ...onTwoRows(say("book")), say("writer"))}</div>`;
