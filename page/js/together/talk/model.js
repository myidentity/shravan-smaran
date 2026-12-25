// The club's talk, on this page: what is said of it in the call (`server/MESSAGES.md`, "Data messages in a discussion"), and what
// that means for this page's microphone. Whether one is open, and how far it goes, stands in the server's `state`.

export class Discussion {
  /** `club` is the page's one model. */
  constructor(club) {
    this.club = club;
  }

  /** The open one as the server tells it, or null. */
  get open() {
    return this.club.state?.discussion ?? null;
  }

  /** The name of the track that her microphone gets in the club's room: Svaram hears only those of this talk. */
  get track() {
    return this.open ? `talk-${this.open.number}` : "talk";
  }

  /** After every `state` of the server's, before sound, microphone and call are brought to where she is. `before`: the last one. */
  follow(before) {}

  /** A message of Svaram's in the club's room. */
  told(message) {}
}
