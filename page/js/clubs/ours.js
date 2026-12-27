// The clubs of the app's own have their name and what they are for in the language that the page is in: the words are the app's, and the server says which club it is (`ours`: `server/ours.py`).
// What somebody wrote who started a club stays as it was written.

/** Before each drawing, for the page may be in another language by now. `say`: the words of the block `clubs`; `clubs`: whatever the server said of a club, each with its `name`. */
export function inThisLanguage(say, clubs) {
  for (const club of clubs) {
    if (!club?.ours) continue;
    club.written ??= club.about; // the server's own sentence for it, which may come back as the reason why it suits
    Object.assign(club, { name: say(`ours.${club.ours}.name`), about: say(`ours.${club.ours}.about`) });
  }
}
