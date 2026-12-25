// The letters on the screen stay where they are, whatever comes or goes above them; and what she has just sent, or is asked about, is in view. A browser of its own does the
// first only in part, and not on every phone.

let hers = null; // the numbers of her own letters that have stood here; null: she has not come to them yet
let asked = null; // the one she was asked about when the page was drawn last

const find = (list, number) => list.querySelector(`[data-key="${number}"]`);

/** Before a drawing. Gives what is to be called after it. */
export function holdsStill(app) {
  const list = app.querySelector(".letters");
  const top = app.querySelector(".crown")?.getBoundingClientRect().bottom;
  const stood = list && [...list.children].map((one) => ({ one, at: one.getBoundingClientRect() })).filter(({ at }) => at.bottom > top).map(({ one, at }) => ({ one, at: at.top }));
  return (club) => {
    const there = app.querySelector(".letters");
    const mark = there === list && stood?.find(({ one }) => one.isConnected);
    if (mark) there.scrollTop += mark.one.getBoundingClientRect().top - mark.at;
    look(there, club);
  };
}

/** What has just come of hers, and the letter that the question is about. */
function look(list, { aside, letters }) {
  if (!list) {
    asked = null;
    hers = aside?.what === "write" ? (hers ?? new Set()) : null;
    return;
  }
  const now = letters.told.letters.filter(({ you }) => you).map(({ number }) => number);
  const come = hers && now.filter((number) => !hers.has(number)).at(-1);
  hers = new Set(now);
  if (come) find(list, come).scrollIntoView({ block: "nearest" });
  if (letters.asked !== asked && letters.asked !== null) find(list, letters.asked).scrollIntoView({ block: "nearest" });
  asked = letters.asked;
}
