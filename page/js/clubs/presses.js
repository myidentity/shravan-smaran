// What the buttons of the shelf of clubs do. Asking is that of the shelf of books. The page they stand on has the model as `page.clubs`.

import { PRESSES as OF_A_SHELF } from "../shelf/presses.js";

const { example, ask_shelf, speak_shelf, done_speaking, whole_shelf, ask_anew, type_shelf } = OF_A_SHELF;
const ASKING = { example, ask_shelf, speak_shelf, done_speaking, whole_shelf, ask_anew, type_shelf };

export const PRESSES = {
  ...Object.fromEntries(Object.entries(ASKING).map(([name, does]) => [name, ({ clubs }, value) => does({ shelf: clubs }, value)])),

  one_club: ({ clubs }, id) => clubs.show(id),
  back_to_clubs: ({ clubs }) => clubs.leaveTheSheet(),
  come_along: ({ clubs }) => void clubs.comeAlong(),
};
