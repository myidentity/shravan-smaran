// A phone's keyboard: with it open there is less to see than the browser's window is high.

const KEYBOARD = 120; // pixels: so much lower at once is a keyboard

/** Keeps `--seen`, the height that is left, for the style. True while a keyboard is open. */
export function room() {
  const { height = innerHeight } = window.visualViewport ?? {};
  const style = document.documentElement.style;
  if (innerHeight - height <= KEYBOARD) {
    style.removeProperty("--seen");
    return false;
  }
  style.setProperty("--seen", `${height}px`);
  scrollTo(0, 0); // a phone may have pushed the whole page up to show the field
  return true;
}
