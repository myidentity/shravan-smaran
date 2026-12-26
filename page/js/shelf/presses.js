// What the buttons of the shelf do. `shelf` is the model (`model.js`).

export const PRESSES = {
  shelf_again: ({ shelf }) => shelf.open(),

  // A book that is not here; what one that is does, stands in `alone/presses.js`
  one_book: ({ shelf }, id) => shelf.show(id),
  back_to_shelf: ({ shelf }) => shelf.show(null),

  // Asking
  example: ({ shelf }, number) => shelf.say(shelf.told.examples[number - 1]),
  ask_shelf: ({ shelf }) => shelf.say(shelf.words),
  speak_shelf: ({ shelf }) => void shelf.speak(),
  done_speaking: ({ shelf }) => void shelf.done(),

  // And out of it
  whole_shelf: ({ shelf }) => shelf.toTheWhole(),
  ask_anew: ({ shelf }) => shelf.toTheWhole({ anew: true }),
  type_shelf: ({ shelf }) => shelf.toTheWhole({ anew: true }),
};
