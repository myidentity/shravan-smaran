// What the buttons of the open evening do, beside those of `../presses.js`. What must happen in the tap itself (the microphone, the first sound) stands before any await.

import { PRESSES as OF_THE_CLUBS } from "../clubs/presses.js";
import { clubAddress, READ_TO_HER, SEE_CARDS } from "../keep.js";
import { goOn, PRESSES as OF_A_CLUB } from "../presses.js";
import { PRESSES as OF_STARTING } from "../starting/presses.js";
import { PRESSES as OF_THE_TALK } from "../together/talk/presses.js";

const toHerBook = (sign) => () => location.assign(`/${sign}`); // the evening is one with the first book
const { talk, stop_talking, pause, listen, leave } = OF_A_CLUB;
const { svaram_done, hear_them, type_svaram, send_svaram, back_to_talk, mic_again } = OF_THE_TALK;

export const PRESSES = {
  ...OF_STARTING,
  ...OF_THE_CLUBS,
  talk, stop_talking, mic_again, pause, listen, leave, svaram_done, hear_them, type_svaram, send_svaram, back_to_talk,

  // The first screen, and the end
  back: () => location.assign("/"),
  read_to_me: toHerBook(READ_TO_HER),
  cards: toHerBook(SEE_CARDS), // they are hers there: this page's own row has none

  /** The one tap that lets the book, the three and Svaram sound later. */
  join_now(evening) {
    evening.wake();
    return evening.joinNow();
  },

  to_her_club: () => location.assign(clubAddress()),
  start_a_club: (evening) => evening.startAClub(),

  /** "Not now": the count is hers alone. */
  wait: leave,

  /** "And then?": on with the book. */
  go_on: (evening) => goOn(evening),
  end_evening: (evening) => evening.end(),

  ask_svaram: (evening) => evening.askSvaram(),

  /** The phone said no to the microphone. */
  listen_only(evening) {
    evening.closeMic();
    evening.draw();
  },
};
