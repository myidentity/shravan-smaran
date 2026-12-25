// What the presses do on the club's page of a club that writes, and where its letters stand. `club.aside`: `{what: "letters", night}` while they are open.

import { beginAnew } from "./waits.js";

export const PRESSES = {
  /** "See what they wrote": the letters of a night, for whoever has finished it. */
  async letters(club, night = 1) {
    beginAnew();
    if (await club.letters.show(Number(night))) return club.change({ aside: { what: "letters", night: Number(night) }, trouble: false });
    club.complain();
    club.draw();
  },

  /** Back to the club's page. */
  letters_shut(club) {
    club.letters.shut();
    club.change({ aside: null, trouble: false });
  },

  // "Take it back": one question first
  take_back: (club, number) => ((club.letters.asked = Number(number)), club.change({ trouble: false })),
  keep_it: (club) => ((club.letters.asked = null), club.change({ trouble: false })),

  /** One press is one asking: a second would be told that the letter is gone, as if it had not worked. */
  async take_back_sure(club, number) {
    if (club.busy) return;
    club.change({ busy: "take_back", trouble: false });
    const answer = await club.letters.takeBack(Number(number));
    club.busy = null;
    if (!answer) club.complain();
    club.draw();
  },
};
