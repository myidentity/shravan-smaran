// "Leave this club", on the club's page of every way: one question, then she is somebody with a book of her own again. `club.aside`: `{what: "leave"}`.

export const PRESSES = {
  leave_club: (club) => club.change({ aside: { what: "leave" }, trouble: false }),
  leave_sure: (club) => club.send("leave_club"),
};
