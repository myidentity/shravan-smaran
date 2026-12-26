// The day and the hour at which a club meets, as they are chosen: today and the six days after it, each half hour from 6:00 to 23:30, in India's time. Where a club is started the
// server says what day and how late it is there, and the phone's own clock only how long ago that was, for a page may stay open over midnight. On the club's page nobody says it, and the
// phone's clock is all there is: an hour that is over meanwhile is refused by the server.

const HALF_AN_HOUR = 30 * 60 * 1000; // milliseconds
const OF_A_DAY = 48; // half hours
const DAYS = 7; // that can be chosen
export const FIRST = 12, LAST = 47; // half hours after midnight: 6:00 and 23:30
const SUNDAY = 6, EIGHT = 40;
const AHEAD = 11; // half hours that India is ahead of Greenwich
const THURSDAY = 3; // the first day that a clock counts from

/** What time it is in India now. `india`: `{weekday, half_hours}` as the server said it `ago` milliseconds before. `turned`: how many midnights have passed since. */
export function today({ weekday, half_hours }, ago) {
  const passed = half_hours + Math.floor(Math.max(0, ago) / HALF_AN_HOUR);
  const turned = Math.floor(passed / OF_A_DAY);
  return { turned, weekday: (weekday + turned) % 7, half_hours: passed % OF_A_DAY };
}

/** The same by the phone's own clock, wherever the phone is. */
export function inIndia(clock = Date.now()) {
  const passed = Math.floor(clock / HALF_AN_HOUR) + AHEAD;
  return { weekday: (Math.floor(passed / OF_A_DAY) + THURSDAY) % 7, half_hours: passed % OF_A_DAY };
}

/** Which day it is in India, as a number that grows by one at each midnight there. */
export const dayInIndia = (clock = Date.now()) => Math.floor((Math.floor(clock / HALF_AN_HOUR) + AHEAD) / OF_A_DAY);

/** The half hours of a day that are still to come. `days`: how many days from today. */
export function halfHours(now, days) {
  const first = days === 0 ? Math.max(FIRST, now.half_hours + 1) : FIRST;
  return Array.from({ length: Math.max(0, LAST - first + 1) }, (_, k) => first + k);
}

/** The coming Sunday at eight in the evening; when that is this very evening and over, the last day that can be chosen. */
export function comingSunday(now) {
  const days = (SUNDAY - now.weekday + 7) % 7;
  return { days: halfHours(now, days).includes(EIGHT) ? days : DAYS - 1, half_hour: EIGHT };
}

/** The same day at the half hour that is wanted, or at the nearest one that is still to come. */
export function fitting(now, { days, half_hour }) {
  const left = halfHours(now, days);
  return { days, half_hour: left.includes(half_hour) || !left.length ? half_hour : Math.min(LAST, Math.max(left[0], half_hour)) };
}

/** Every day that can be chosen: {days, weekday, off}. `off`: nothing is left of it. */
export const week = (now) => Array.from({ length: DAYS }, (_, days) => ({ days, weekday: (now.weekday + days) % 7, off: halfHours(now, days).length === 0 }));

/** As `../together/hour.js` says an hour. */
export const asHour = (now, { days, half_hour }) => ({ meeting: false, days, weekday: (now.weekday + days) % 7, of_day: Math.floor(half_hour / 2), minute: (half_hour % 2) * 30 });

/** The number of the day in its month, or nothing where the phone's clock is of another day than India. */
export function dateOf(now, days, clock = Date.now()) {
  const at = (more) => new Date(clock + more * OF_A_DAY * HALF_AN_HOUR);
  const said = (what, more) => new Intl.DateTimeFormat("en-GB", { timeZone: "Asia/Kolkata", ...what }).format(at(more));
  const weekday = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"].indexOf(said({ weekday: "short" }, 0));
  return weekday === now.weekday ? said({ day: "numeric" }, days) : "";
}
