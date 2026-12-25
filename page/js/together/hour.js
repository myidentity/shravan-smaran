// When a club meets, in the words of the reader's language: "Tonight at 8 pm", "Sunday at 8 pm", "We are meeting now.". What the server says of it stands in
// `server/MESSAGES.md`, `club.hour`; the days and half hours are those of India, whatever the phone's own clock says.

const NOON = 12, EVENING = 18; // "tonight" from here on, else "today"
const PARTS = [[4, "night"], [12, "morning"], [16, "afternoon"], [19, "evening"], [24, "night"]]; // until which hour of the day each part goes

/** "8 pm", "8:30 pm"; in Kannada the part of the day stands before the number. */
export function clock(say, { of_day: hour, minute }) {
  const [, part] = PARTS.find(([until]) => hour < until);
  const number = `${hour % NOON || NOON}${minute ? `:${String(minute).padStart(2, "0")}` : ""}`;
  return say(`hour.${hour < NOON ? "before_noon" : "after_noon"}`, { number, part: say(`hour.parts.${part}`) });
}

/** The day and the hour in one, or that they meet now. `hour`: as the server tells it, or as it is being chosen: {days, weekday, of_day, minute}. */
export function when(say, hour) {
  if (hour.meeting) return say("hour.now");
  const day = hour.days === 0 ? (hour.of_day >= EVENING ? "tonight" : "today") : hour.days === 1 ? "tomorrow" : null;
  return day ? say(`hour.${day}`, { clock: clock(say, hour) }) : say("hour.on")[hour.weekday].replace("{clock}", clock(say, hour));
}

const MEETS_FOR = 3 * 60 * 60 * 1000; // milliseconds after the hour in which they meet; after them no day is set

/** The hour as it is now on a page that stays open: it comes before the server has looked, and three hours later there is no day. */
export function meets(club) {
  const { hour } = club.state.club;
  if (!hour) return null;
  const left = club.left(hour.left_ms);
  if (left > 0) return hour;
  return !hour.meeting && left > -MEETS_FOR ? { ...hour, meeting: true } : null;
}

// ---- choosing one: today and the six days after it, each half hour from 6:00 to 23:30, in India

const DAYS = 7, FIRST = 12, LAST = 47; // half hours counted from midnight
const A_DAY = 24 * 60 * 60 * 1000, HALF_AN_HOUR = 30 * 60 * 1000, INDIA = 11 * HALF_AN_HOUR; // before Greenwich
const SUNDAY = 6, EIGHT = 40; // offered to whoever has not chosen yet

/** The days that can be chosen: {days, weekday, date, from}, `from` the first half hour of it that is still to come. Who has only minutes left of today is not offered it. */
export function daysToCome(now = Date.now()) {
  const over = Math.floor(((now + INDIA) % A_DAY) / HALF_AN_HOUR);
  return Array.from({ length: DAYS }, (_, days) => {
    const day = new Date(now + INDIA + days * A_DAY); // read as if it were Greenwich
    return { days, weekday: (day.getUTCDay() + 6) % 7, date: day.getUTCDate(), from: days ? FIRST : Math.max(FIRST, over + 1) };
  }).filter(({ from }) => from <= LAST);
}

export const halfHours = ({ from }) => Array.from({ length: LAST - from + 1 }, (_, k) => from + k);
export const asHour = ({ days, weekday }, half) => ({ days, weekday, of_day: Math.floor(half / 2), minute: (half % 2) * 30 });

/** What the chooser begins with: the day that is set, or the coming Sunday at eight. */
export function chosenFirst(hour, now = Date.now()) {
  const all = daysToCome(now);
  const half = hour && !hour.meeting ? hour.of_day * 2 + (hour.minute >= 30) : EIGHT;
  const wanted = hour && !hour.meeting ? ({ days }) => days === hour.days : ({ weekday, from }) => weekday === SUNDAY && from <= EIGHT;
  const day = all.find(wanted) ?? all.at(1);
  return within(day.days, half, now);
}

/** The same choice on this day, or the nearest one that is to come. */
export function within(days, half, now = Date.now()) {
  const all = daysToCome(now);
  const day = all.find((one) => one.days === days) ?? all[0];
  return { days: day.days, half: Math.min(LAST, Math.max(day.from, half)) };
}
