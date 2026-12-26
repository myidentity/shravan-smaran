// What the presses do where a letter is written. `club.aside`: `{what: "write", night, from}`; `from`: "letters" where she has come from them, else null.

import { attend, hearTheField } from "./field.js";

const isWriting = ({ aside }) => aside?.what === "write";

export const PRESSES = {
  /** "Write to them". The field is there in the tap itself. The letters of that night are open behind it: they say who will read it, and hers stands among them when it is sent. */
  async write(club, night) {
    const { letters } = club, wanted = Number(night);
    hearTheField(club);
    letters.about = wanted;
    const isOver = !letters.mayWrite;
    club.change({ aside: { what: "write", night: wanted, from: club.aside?.what === "letters" ? "letters" : null }, trouble: false });
    if (!isOver) attend();
    if (letters.night === wanted && letters.told && !isOver) return;
    if ((await letters.show(wanted)) || !isWriting(club)) return;
    club.complain();
    club.change({ aside: null });
  },

  /** Back to where she came from. Her words stay in the draft. */
  write_back(club) {
    if (club.aside.from && club.letters.told) return club.change({ aside: { what: "letters", night: club.aside.night } });
    club.letters.shut();
    club.change({ aside: null });
  },

  /** "Send": sent, she stands among the letters again; else her words stay in the field. */
  async letter_send(club) {
    const { night } = club.aside;
    if ((await club.letters.send(night)) && isWriting(club)) club.change({ aside: { what: "letters", night } });
  },
};
