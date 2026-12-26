// What she says to the shelf, as one recording in whatever kind this phone makes. Nothing of it is kept: it is given once to whoever asked for it.

const LONGEST = 12000; // milliseconds; then it ends by itself

export const canRecord = () => typeof MediaRecorder === "function";

export class Recording {
  /** Begins at once. `over()`: the longest time has passed. */
  constructor(track, over) {
    const pieces = [];
    this.recorder = new MediaRecorder(new MediaStream([track]));
    this.whole = new Promise((resolve) => (this.recorder.onstop = () => resolve(new Blob(pieces, { type: this.recorder.mimeType }))));
    this.recorder.ondataavailable = ({ data }) => pieces.push(data);
    this.recorder.start();
    this.clock = setTimeout(over, LONGEST);
  }

  /** It is over: gives all of it. */
  end() {
    clearTimeout(this.clock);
    if (this.recorder.state !== "inactive") this.recorder.stop();
    return this.whole;
  }
}

/** The words of a recording, "" where nothing was heard, null where none came. It is sent once, with the word that the server gave for it. */
export async function wordsOf(sound, word) {
  try {
    const answer = await fetch(`/shelf/heard/${word}`, { method: "POST", body: sound, headers: { "Content-Type": sound.type } });
    return answer.ok ? (await answer.json()).text : null;
  } catch {
    return null;
  }
}
