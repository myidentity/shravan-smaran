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
