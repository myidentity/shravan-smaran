// A press that lasts. `button[data-hold]` is down for as long as a finger rests on it, and up when the finger goes, however it goes: lifted, slid off, taken by the phone, joined by a second one, or the page out of sight. Where a press comes
// without any finger (a keyboard, a switch, a screen reader) one begins it and the next one ends it.

const OFF = 40; // pixels: so far beside the press a finger has slid off it; one that is held down rolls a little
const ITS_CLICK = 1000; // milliseconds: a click so soon after a finger is that finger's own

/** `down(button)` and `up()` are told; `isDown()` says whether it lasts still, for it may also end by itself: then `up` is told when the finger goes all the same. */
export function hearsHolds(app, { down, up, isDown }) {
  let finger = null; // the one that rests, and on which button
  let button = null;
  let touched = -Infinity;
  const holds = ({ target }) => target.closest?.("button[data-hold]");
  const isOff = ({ clientX: x, clientY: y }) => {
    const { left, right, top, bottom } = button.getBoundingClientRect();
    return x < left - OFF || x > right + OFF || y < top - OFF || y > bottom + OFF;
  };

  function goes() {
    const wasFinger = finger !== null;
    if (wasFinger) touched = performance.now();
    finger = null;
    if (wasFinger || isDown()) up();
  }

  const all = { capture: true };
  addEventListener("pointerdown", (event) => {
    if (finger !== null || isDown()) return goes(); // another one, wherever it lands
    if (!holds(event) || !event.isPrimary || event.button > 0) return;
    [finger, button, touched] = [event.pointerId, holds(event), performance.now()];
    try {
      button.setPointerCapture(finger);
    } catch {
      // it has gone already; its `pointerup` is on the way
    }
    down(button);
  }, all);
  for (const end of ["pointerup", "pointercancel"]) addEventListener(end, ({ pointerId }) => pointerId === finger && goes(), all);
  addEventListener("lostpointercapture", ({ pointerId, target }) => pointerId === finger && [button, document].includes(target) && goes(), all);
  addEventListener("pointermove", (event) => event.pointerId === finger && isOff(event) && goes(), all);
  for (const end of ["touchend", "touchcancel"]) addEventListener(end, ({ touches }) => finger !== null && touches.length === 0 && goes(), all);
  for (const end of ["blur", "pagehide"]) addEventListener(end, ({ target }) => (target === window || target === document) && goes());
  document.addEventListener("visibilitychange", () => document.hidden && goes());

  addEventListener("mousedown", (event) => (finger !== null || holds(event)) && event.preventDefault(), all); // or a field that has come under the finger would lose the keyboard to it
  // The phone's own menu, and a picture that is dragged, would take the finger away.
  for (const own of ["contextmenu", "dragstart", "selectstart"]) app.addEventListener(own, (event) => (finger !== null || holds(event)) && event.preventDefault());

  app.addEventListener("click", (event) => {
    if (!holds(event)) return;
    event.stopImmediatePropagation();
    if (event.detail > 0 && performance.now() - touched < ITS_CLICK) return;
    if (isDown()) up();
    else down(holds(event));
  }, all);
}
