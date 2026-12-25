// What the buttons of the cards do, on both pages. `cards` is the model (`model.js`) of whoever's page it is.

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
};

/** To the screen she came from. */
export function leaveThem(page) {
  page.cards.close();
  page.draw();
}
