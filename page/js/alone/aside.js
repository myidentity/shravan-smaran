// What a drawing does not do for a piece of the printed page that stands over the book (`screens/aside.js`): from where it is seen, that the screen under it takes no press, and where the
// keyboard is. The screen under it stays drawn: the text keeps its place, and the phone's own controls find their buttons.

/** What its buttons do. */
export const PRESSES = {
  comes_from: (reader) => reader.change({ aside: { what: "comes_from" } }),
  milestones: (reader) => reader.change({ aside: { what: "milestones" } }),
  piece: (reader, address) => reader.change({ aside: { what: "piece", address } }),
  put_away: (reader) => reader.change({ aside: null }),
};

/** To be called once. Gives what is to be called after each drawing. */
export function keepsPiece(app) {
  let was = null;
  return () => {
    const now = app.querySelector(".piece");
    app.querySelector("main")?.toggleAttribute("inert", now !== null);
    if (now === was) return;
    was = now;
    if (!now) return void app.querySelector(".opens")?.focus({ preventScroll: true });
    const paper = now.querySelector(".moved");
    paper.scrollTop = paper.scrollHeight; // the foot of its paragraph is what was seen small
    now.querySelector(".round").focus({ preventScroll: true });
  };
}
