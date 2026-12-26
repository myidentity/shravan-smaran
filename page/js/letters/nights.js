// The nights after which people of a club write to each other, as `state.page` tells of them (server/MESSAGES.md).

/** The row of the letters after this night, or null: nobody has written, or she is not told that somebody has. */
export const after = (nights = [], number) => nights.find(({ night }) => night === number) ?? null;

/** Whether somebody has finished this night: of whom it is told that they stand in `night`, and there at `stage`. */
export const hasFinished = ({ night = 1, stage }, number) => night > number || (night === number && stage === "finished");
