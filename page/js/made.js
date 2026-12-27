// A page that was made by other files than the server has now loads itself anew, once for one word (`server/MESSAGES.md`, "A page that was made by other files"). It
// waits for a moment in which nothing would be lost: no sound, no call, no microphone, no picture of what she kept, no words of hers that stand nowhere else.

const LOADED_FOR = "loaded-for"; // the words for which this tab has loaded itself already
const LOOK = 250; // milliseconds between two looks
const STILL = 1000; // so long nothing has gone on, and no finger has touched the page

/** `line`: the page's line to the server; `model`: what the page knows (`Reader`, `Club` or `Evening`). To be called once, before the line is opened. */
export function loadsAnew(line, model) {
  let word = null; // of the files that the server has now, if this page was made of others
  let since = Date.now(); // when something last went on
  const goesOn = () => (since = Date.now());
  line.made = (told) => {
    word = told === document.documentElement.dataset.made ? null : told;
    goesOn();
  };
  addEventListener("pointerdown", goesOn, true);
  setInterval(() => {
    if (word === null) return;
    // without a line nothing would come; and a page that a newer one has replaced, whose line is closed, would take her place back
    if (!line.greeted || isUsed(model) || hasWords(model)) return goesOn();
    if (Date.now() - since < STILL) return;
    const isFirst = remembers(word);
    word = null;
    if (isFirst) location.reload();
  }, LOOK);
}

/** Something sounds, hears, is asked, waits for its answer, or is being read. Who reads alone has microphone and call in `talk`. */
function isUsed(model) {
  const { mic, call } = model.talk ?? model;
  return Boolean(
    model.book.playing || model.said?.isHeard || model.turns?.now || mic.state !== "off" || call.wanted || call.inside || model.state?.count
    || model.question || model.asking || model.waiting > 0 || model.busy || model.bringing || model.cards.isOpen || model.share?.isOpen || model.shelf?.isOpen || model.clubs?.isUsed || model.cards.untold.length > 0
    || (model.place === "text" && !document.hidden) // the text is before her eyes: a new page would begin at the first screen
  );
}

/** Words in a field, also in one that is behind another screen, and a club that is being started: they are kept nowhere but on this page. */
function hasWords(model) {
  const fields = [...document.querySelectorAll("input, textarea")].map(({ value }) => value);
  return [...fields, model.letters?.draft, !model.you && model.name].some((words) => words && words.trim() !== "") || Boolean(model.starting?.step);
}

/** Whether this tab has not loaded itself for this word yet; from now on it has. Where nothing can be remembered the page stays: it would load itself for ever. */
function remembers(word) {
  try {
    const words = JSON.parse(sessionStorage.getItem(LOADED_FOR)) ?? [];
    if (words.includes(word)) return false;
    sessionStorage.setItem(LOADED_FOR, JSON.stringify([...words, word]));
    return true;
  } catch {
    return false;
  }
}
