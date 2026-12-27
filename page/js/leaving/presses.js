// "Leave this club", on the club's page of every way: one question, then she is somebody with a book of her own again. `club.aside`: `{what: "leave"}`. And taking somebody else out of it, by
// whoever started it (`take_out.js`).

import { mayBeFound } from "../together/doors.js";
import { ofTheClub } from "../together/screens/club_page.js";

export const PRESSES = {
  leave_club: (club) => club.change({ aside: { what: "leave" }, trouble: false }),

  /** The server's `left` leads her to her own book (`../club.js`, `hasLeft`). */
  async leave_sure(club) {
    if (club.replaced && !(await club.comeBack())) return; // a newer page had taken this one's place
    club.send("leave_club");
  },

  /** The question keeps who it is about: once they are out, no page is told of them any more. */
  take_out: (club, id) => club.change({ aside: { what: "take_out", one: ofTheClub(club, Number(id)) }, trouble: false }),
  async take_out_sure(club, id) {
    const { one } = club.aside;
    const canStillCome = mayBeFound(club) && club.state.club.door !== "shut";
    await club.send("take_out", { person: Number(id) }, { then: { aside: canStillCome ? { what: "nobody_new", one } : null } });
  },
  leave_open: (club) => club.change({ aside: null, trouble: false }),
};
