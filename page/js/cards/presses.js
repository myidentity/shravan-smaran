// What the buttons of the cards do, on both pages. `cards` is the model (`model.js`) of whoever's page it is.

export const PRESSES = {
  // The two places at the foot, and "See the cards"
  cards: ({ cards }) => (cards.close(), cards.open()),
  book: leaveThem,

  show: ({ cards }) => cards.turn(true),
  front: ({ cards }) => cards.turn(false),
  say: ({ cards }) => cards.readAloud(),
  forgot: ({ cards }) => cards.press("forgot"),
  remembered: ({ cards }) => cards.press("remembered"),
  not_today: ({ cards }) => cards.press("not_today"),
  try_again: ({ cards }) => cards.tryAgain(),
};

/** To the screen she came from. */
function leaveThem(page) {
  page.cards.close();
  page.draw();
}
