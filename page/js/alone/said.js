// An answer in writing, said aloud on a press.

export class Said {
  /** `failed()`: it cannot be heard; `changed()`: it begins to be heard, or is over. */
  constructor(failed, changed) {
    Object.assign(this, { failed, changed, audio: null, isHeard: false });
  }

  /** In the tap itself. */
  play(word) {
    this.audio ??= this.listenedTo(new Audio());
    const { audio } = this;
    audio.src = `/said/${encodeURIComponent(word)}`;
    audio.play().catch((problem) => {
      if (problem.name !== "AbortError" && audio === this.audio) this.failed();
    });
  }

  listenedTo(audio) {
    audio.addEventListener("playing", () => this.heard(true));
    for (const over of ["pause", "ended", "error"]) audio.addEventListener(over, () => this.heard(false));
    return audio;
  }

  heard(isHeard) {
    if (isHeard === this.isHeard) return;
    this.isHeard = isHeard;
    this.changed();
  }

  stop() {
    this.audio?.pause();
  }
}

