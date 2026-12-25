// "Leave this club", on the club's page of every way: one question, then she is somebody with a book of her own again. `club.aside`: `{what: "leave"}`.

export const PRESSES = {
  leave_club: (club) => club.change({ aside: { what: "leave" }, trouble: false }),

  /** The server's `left` leads her to her own book (`../club.js`, `hasLeft`). */
  async leave_sure(club) {
    if (club.replaced && !(await club.comeBack())) return; // a newer page had taken this one's place
    club.send("leave_club");
  },
};
