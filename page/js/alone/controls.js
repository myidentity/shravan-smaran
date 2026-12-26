// The phone's own controls (its locked screen, the button on a pair of headphones): each does what the page's button does that
// stands on the screen now.

const DOES = { play: ["listen", "go_on"], pause: ["pause"], stop: ["pause"], previoustrack: ["again"] };
const STATE = { reading: "playing", paused: "paused", asking: "paused", ended: "paused" };

export class Controls {
  /** `press(names)` presses the first of these buttons that is there. */
  constructor(press) {
    this.session = navigator.mediaSession ?? null;
    for (const [name, buttons] of Object.entries(DOES)) this.offer(name, () => press(buttons));
  }

  offer(name, act) {
    try {
      this.session?.setActionHandler(name, act);
    } catch {
      // This browser does not know that control.
    }
  }

  /** Says what is being read, in her language. `title`: what the part is called. */
  show(place, title, say) {
    if (!this.session) return;
    this.session.playbackState = STATE[place] ?? "none";
    if (this.title === title || !window.MediaMetadata) return;
    this.title = title;
    this.session.metadata = new MediaMetadata({ title, artist: say("writer"), album: say("book") });
  }
}
