// What the shelf needs of the page beside its drawing: the field, whose words are hers alone, and her place on the shelf.

const ROWS = 3; // of the field, at most
const FIELD = ".mood textarea";

/** To be called once. Gives what is to be called after each drawing. `press(button)` does what a finger on it would. */
export function keepsShelf(app, shelf, press) {
  const growsByItself = CSS.supports("field-sizing", "content");
  let rolls = null, tops = null, view = null; // what is moved by her finger; where it stands, for the shelf and for what was found; and which of the two it is

  /** Before it is drawn anew, or another screen takes its place. */
  const keep = () => {
    if (rolls?.isConnected) tops[view] = rolls.scrollTop;
  };
  app.addEventListener("scroll", ({ target }) => target === rolls && keep(), { capture: true, passive: true });
  app.addEventListener("click", keep, true); // also of a movement that the browser has not told of yet

  app.addEventListener("input", ({ target }) => {
    if (!target.matches(FIELD)) return;
    const wasEmpty = !shelf.words.trim();
    shelf.words = target.value;
    if (wasEmpty === !shelf.words.trim()) grow(target);
    else shelf.draw(); // now it can be sent, or no more
  });
  app.addEventListener("keydown", (event) => {
    if (!event.target.matches(FIELD) || event.key !== "Enter" || event.shiftKey || event.isComposing) return;
    event.preventDefault();
    press(app.querySelector(".sends"));
  });

  /** As many rows as what stands in it needs, where the browser does not see to it. */
  function grow(area) {
    if (growsByItself) return;
    area.rows = 1;
    area.rows = Math.min(ROWS, Math.round(area.scrollHeight / parseFloat(getComputedStyle(area).lineHeight)));
  }

  function fill() {
    const area = app.querySelector(FIELD);
    if (!area) return;
    if (area.value !== shelf.words) area.value = shelf.words;
    grow(area);
    if (area.readOnly) area.blur(); // the keyboard goes while it looks
    else if (shelf.wantsField) area.focus({ preventScroll: true });
    shelf.wantsField = false;
  }

  /** It stands where she left it; what has just come is seen from its top. */
  function stand() {
    const now = app.querySelector(".rolls"), what = shelf.phase === "found" ? "found" : "whole";
    if (now && (now !== rolls || tops !== shelf.tops || view !== what)) now.scrollTop = shelf.tops[what];
    [rolls, tops, view] = [now, shelf.tops, what];
  }

  return () => {
    fill();
    stand();
  };
}
