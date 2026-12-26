// The phone's own back key does what the arrow on the screen does, and leaves the app only from a screen that has none: a first one.
//
// The key takes a browser back over one entry of its history. So while an arrow stands on the screen some entries lie over the one the page was opened with, all of them with the same
// address and nothing in them but a number; the key takes one away, and the arrow is pressed. Where no arrow stands the page goes back by itself to the entry it was opened with, and the
// next press of the key leaves. A phone's browser skips every entry that was laid down without a touch since the key was last pressed: so all of them are laid at a touch, enough for
// the longest way out.

const DEEP = 6; // screens between the innermost arrow and a first screen, and one or two to spare
const ARROW = "button.round[data-press]";
const DRAWN = ".phone";
const NOT_SAID_YET = ".awaited"; // the server has not said yet where she is

const at = () => history.state?.inside ?? 0; // 0: the entry the page was opened with

/** `press(button)` does what a finger on it would; `isFirst(button)`: its arrow leads to another page, and so does the key by itself. Gives what is to be called after each drawing. */
export function hearBackKey(app, press, isFirst = () => false) {
  let was = at();
  let touched = false; // since the key was last pressed
  let returns = false; // the page is on its way to the entry it was opened with

  const arrow = () => {
    const one = app.querySelector(ARROW);
    return one && !isFirst(one) ? one : null;
  };

  function follow() {
    if (returns || !app.querySelector(DRAWN) || app.querySelector(NOT_SAID_YET)) return;
    if (arrow()) {
      if (touched || at() === 0) for (let k = at() + 1; k <= DEEP; k++) history.pushState({ inside: k }, "");
    } else if (at() > 0) {
      returns = true;
      history.go(-at());
    }
    was = at();
  }

  addEventListener("popstate", () => {
    const before = was, own = returns;
    was = at();
    touched = false;
    if (own && was > 0) return; // the key was pressed meanwhile: the page is still on its way
    returns = false;
    const one = arrow();
    if (!own && was < before && one && !["aria-disabled", "aria-busy"].some((name) => one.getAttribute(name) === "true")) press(one);
    follow();
  });
  for (const kind of ["click", "keydown"]) addEventListener(kind, () => ((touched = true), follow()));
  addEventListener("pageshow", () => ((returns = false), (was = at()), follow())); // also one that the browser had put aside whole

  return follow;
}
