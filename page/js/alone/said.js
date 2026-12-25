// An answer in writing, said aloud on a press.

export class Said {
  /** `failed()`: it cannot be heard. */
  constructor(failed) {
    this.failed = failed;
    this.audio = null;
  }

  /** In the tap itself. */
  play(word) {
    this.audio ??= new Audio();
    const { audio } = this;
    audio.src = `/said/${encodeURIComponent(word)}`;
    audio.play().catch((problem) => {
      if (problem.name !== "AbortError" && audio === this.audio) this.failed();
    });
  }

  stop() {
    this.audio?.pause();
  }
}

