// What the presses do where a letter is written. `club.aside`: `{what: "write", night}`.

export const PRESSES = {
  /** "Write to them". The letters of that night are open behind it, so that hers stands among them when it is sent. */
  async write(club, night = 1) {
    if (club.letters.night !== Number(night) && !(await club.letters.show(Number(night)))) return club.complain();
    club.change({ aside: { what: "write", night: Number(night) }, trouble: false });
  },

  /** "Send": sent, she stands among the letters again; else her words stay in the field. */
  async letter_send(club) {
    const { night } = club.aside;
    if (await club.letters.send(night)) club.change({ aside: { what: "letters", night } });
  },
};
