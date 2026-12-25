// The field of a letter: it ends where a letter ends, and what she writes stays in view. Heard on the document, before `together/main.js` hears what is typed.

import { fitted } from "../model.js";

const heard = new WeakSet();
const theField = () => document.getElementById("letter");

/** The field takes no more than a letter holds; while a letter is being sent, nothing. */
function hold(letters, field) {
  const { text, caret } = letters.sending ? { text: letters.draft, caret: letters.draft.length } : fitted(letters.draft, field.value, field.selectionStart);
  if (field.value === text) return;
  field.value = text;
  field.setSelectionRange(caret, caret);
}

/** When she writes at the end, and the keyboard takes half of the field, the end is what she sees. */
function toTheEnd() {
  const field = theField();
  if (field && field.selectionStart === field.value.length) field.scrollTop = field.scrollHeight;
}

/** Once for a page. */
export function hearTheField({ letters }) {
  if (heard.has(letters)) return;
  heard.add(letters);
  document.addEventListener("input", ({ target }) => target.id === "letter" && hold(letters, target), true);
  window.visualViewport?.addEventListener("resize", toTheEnd);
}

/** In the tap itself, or the phone's keyboard stays closed. */
export function attend() {
  const field = theField();
  field.focus({ preventScroll: true });
  field.setSelectionRange(field.value.length, field.value.length);
  toTheEnd();
}
