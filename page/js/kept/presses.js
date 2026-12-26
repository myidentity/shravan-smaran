// What she presses where the picture of what she kept stands.

export const PRESSES = {
  share_kept: ({ share }) => share.open(),
  leave_kept: (reader) => (reader.share.close(), reader.draw()),
};

/** After each drawing: what a drawing does not put there itself. */
export function showKept(app, share) {}

/** Once, for the page: what she types. */
export function hearKept(app, share) {}
