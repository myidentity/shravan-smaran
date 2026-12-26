// What the buttons of the cards do, on both pages. `cards` is the model (`model.js`) of whoever's page it is.

import { sendCard } from "../kept/sheet.js";

export const PRESSES = {
  // The places at the foot, and "See the cards". The third leads to another page: see each page's own presses
  cards: ({ cards }) => (cards.close(), cards.open()),
  book: leaveThem,
  back_to_it: leaveThem,

  show: ({ cards }) => cards.turn(true),
  front: ({ cards }) => cards.turn(false),
  say: ({ cards }) => cards.readAloud(),
  forgot: ({ cards }) => cards.press("forgot"),
  remembered: ({ cards }) => cards.press("remembered"),
  not_today: ({ cards }) => cards.press("not_today"),
  try_again: ({ cards }) => cards.tryAgain(),
  send_card: async ({ cards }) => (await sendCard(cards.card)) || cards.draw(), // asked in the tap itself: the phone opens its sheet at no other time. Refused, the press goes
};

/** To the screen she came from. */
export function leaveThem(page) {
  page.cards.close();
  page.draw();
}
