// What she presses where the picture of what she kept stands.

import { cutName } from "./model.js";
import { NAME_AT } from "./screens.js";

/** What a press does there. What was said under the picture is over with the next one. */
const there = (does) => ({ share }, value) => {
  share.notice = null;
  does(share, value);
  share.draw();
};
const leave = there((share) => share.close());

export const PRESSES = {
  /** At the end of a night it is that night's, on the first screen that of the newest one she has finished. Also on a page that a newer one had replaced: it is hers again. */
  share_kept(reader) {
    if (reader.replaced) reader.comeBack();
    reader.share.open((reader.place === "door" ? reader.finishedLast : reader.open).number);
  },
  kept_of: ({ share }, night) => share.open(Number(night)),
  leave_kept: leave,
  to_the_book: leave,
  ask_again: there((share) => share.askAgain()),

  send_kept: there((share) => share.send()),
  keep_picture: there((share) => share.keep()),
  copy_words: there((share) => share.copy()),
  words_done: there((share) => (share.holdsWords = false)),

  change_kept: there((share) => (share.isChanging = true)),
  choose_card: there((share, number) => share.choose(Number(number))),
  change_done: there((share) => share.done()),
};

/** Once, for the page: what she types as her name. */
export function hearKept(app, share) {
  const hear = ({ target, isComposing }) => {
    if (target.id !== NAME_AT) return;
    share.sign(target.value);
    if (!isComposing && target.value !== cutName(target.value)) target.value = cutName(target.value); // a word that the keyboard is still putting together is left alone
  };
  app.addEventListener("input", hear);
  app.addEventListener("compositionend", hear);
  app.addEventListener("keydown", (event) => {
    if (event.target.id !== NAME_AT || event.key !== "Enter" || event.isComposing) return;
    event.preventDefault();
    PRESSES.change_done({ share });
  });
}
