// What the presses do on the club's page of a club that writes, and where its letters stand. `club.aside`: `{what: "letters", night}` while they are open.

export const PRESSES = {
  /** "See what they wrote": the letters of a night, for whoever has finished it. */
  async letters(club, night = 1) {
    if (await club.letters.show(Number(night))) club.change({ aside: { what: "letters", night: Number(night) }, trouble: false });
    else club.complain();
  },

  /** Back to the club's page. */
  letters_shut(club) {
    club.letters.shut();
    club.change({ aside: null, trouble: false });
  },

  // "Take it back": one question first
  take_back: (club, number) => ((club.letters.asked = Number(number)), club.draw()),
  keep_it: (club) => ((club.letters.asked = null), club.draw()),
  take_back_sure: (club, number) => club.letters.takeBack(Number(number)),
};
