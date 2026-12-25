// The day and the hour being chosen, as they stand on the wall: the seven days, and the half hours with a step to either side. On the page where a club is started and on the club's
// own. `days.js` says which there are; what the presses do, each of the two pages says itself.

import { button } from "../alone/screens/frame.js";
import { html } from "../html.js";
import { clock } from "../together/hour.js";
import { asHour, dateOf, halfHours, week } from "./days.js";

/** `now`: what day and how late it is in India; `chosen`: {days, half_hour}. */
export function chooser(say, now, chosen) {
  const all = halfHours(now, chosen.days);
  const at = all.indexOf(chosen.half_hour);
  const day = ({ days, weekday, off }) => html`<button type="button" data-press="day" data-value="${days}" data-key="${days}" aria-pressed="${String(days === chosen.days)}" ${off && html`aria-disabled="true"`}>${
    days === 0 ? say.starting("today") : say.starting("short_days")[weekday]}<small>${dateOf(now, days)}</small></button>`;
  const option = (one) => html`<option value="${one}">${clock(say, asHour(now, { days: 0, half_hour: one }))}</option>`;
  const step = (press, sign, off) => button({ press, sign, label: say.starting(`label.${press}`), kind: "plain", off });
  return html`<div class="days" data-one role="group" aria-label="${say.starting("label.day")}" data-key="days">${week(now).map(day)}</div>
      <div class="half-hours" data-key="half-hours">${step("earlier", "less", at <= 0)}<label class="hour-of"><select class="the-hour" id="hour" aria-label="${
        say.starting("label.hour")}">${all.map(option)}</select></label>${step("later", "plus", at === all.length - 1)}</div>`;
}
