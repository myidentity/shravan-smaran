// What the buttons of the club's page do, and those behind it (`screens/aside.js`). `club.aside`: which of these stands there now, null for the page itself.

import { comingSunday, fitting, inIndia } from "../starting/days.js";
import { copy, invite } from "../starting/invitation.js";
import { speaker } from "../words.js";
import { meets } from "./hour.js";

const HER_BOOK = "/#go-on"; // no secret: her own page goes on at once, in the way she used last

/** What goes into an invitation: her own first name, the club's name and its link, nobody else's name. */
function invitation(club) {
  const words = speaker(club.language);
  const say = { starting: (key, values) => words(`starting.${key}`, values) };
  return { say, name: club.you.name, club: club.state.club.name, link: club.link };
}

/** That day at that half hour, or at the nearest one that is still to come. */
const choose = (club, wanted) => club.change({ aside: { what: "hour", ...fitting(inIndia(), wanted) }, trouble: false });

/** What the chooser begins with: the day that is set, or the coming Sunday at eight. */
function chosenFirst(club) {
  const hour = meets(club);
  return hour && !hour.meeting ? { days: hour.days, half_hour: hour.of_day * 2 + (hour.minute >= 30) } : comingSunday(inIndia());
}

export const PRESSES = {
  read_on: () => location.assign(HER_BOOK),

  /** The page itself again. */
  our_page: (club) => club.change({ aside: null, trouble: false }),

  // The invitation. The phone opens its own sheet only in the tap, so nothing is awaited before
  async invite(club) {
    if ((await invite(invitation(club))) === "none") club.change({ aside: { what: "letter", copied: null } });
  },

  async copy(club) {
    const copied = await copy(invitation(club));
    if (club.aside?.what === "letter") club.change({ aside: { what: "letter", copied } });
  },

  // The next day and hour
  when: (club) => choose(club, chosenFirst(club)),
  day: (club, days) => choose(club, { ...club.aside, days: Number(days) }),
  earlier: (club) => choose(club, { ...club.aside, half_hour: club.aside.half_hour - 1 }),
  later: (club) => choose(club, { ...club.aside, half_hour: club.aside.half_hour + 1 }),
  at_hour: (club, half) => choose(club, { ...club.aside, half_hour: Number(half) }),
  hour_done: (club) => club.send("set_hour", { days: club.aside.days, half_hour: club.aside.half_hour }, { then: { aside: null } }),

  // Somebody who cannot get in
  who: (club, id) => club.change({ aside: { what: "who", id: Number(id) }, trouble: false }),
  let_in_again: (club, id) => club.send("let_in_again", { person: Number(id) }, { then: { aside: null } }),
};
