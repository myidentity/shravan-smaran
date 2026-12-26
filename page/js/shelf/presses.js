// What the buttons of the shelf do. `shelf` is the model (`model.js`).

export const PRESSES = {
  shelf_again: ({ shelf }) => shelf.open(),
};
