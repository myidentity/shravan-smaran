// A phone plays a sound only through an element that a finger has once started. So each element of the page is started
// in the first tap that leads in, with a moment of silence.

const A_SECOND = 8000; // samples

function silence(samples) {
  const bytes = new DataView(new ArrayBuffer(44 + samples));
  const letters = (at, text) => [...text].forEach((letter, k) => bytes.setUint8(at + k, letter.charCodeAt(0)));
  letters(0, "RIFF");
  bytes.setUint32(4, 36 + samples, true);
  letters(8, "WAVEfmt ");
  bytes.setUint32(16, 16, true);
  bytes.setUint16(20, 1, true); // plain samples
  bytes.setUint16(22, 1, true); // one channel
  bytes.setUint32(24, A_SECOND, true); // samples a second
  bytes.setUint32(28, A_SECOND, true); // bytes a second
  bytes.setUint16(32, 1, true);
  bytes.setUint16(34, 8, true); // bits a sample
  letters(36, "data");
  bytes.setUint32(40, samples, true);
  for (let k = 0; k < samples; k++) bytes.setUint8(44 + k, 128);
  return btoa([...new Uint8Array(bytes.buffer)].map((byte) => String.fromCharCode(byte)).join("")); // so many are too many for one call
}

const A_MOMENT = 400; // samples
const made = new Map(); // samples: the address of so much silence

function quiet(samples) {
  if (!made.has(samples)) made.set(samples, `data:audio/wav;base64,${silence(samples)}`);
  return made.get(samples);
}

/** So many seconds in which nothing is heard, to be played like any sound. */
export const quietFor = (seconds) => quiet(seconds * A_SECOND);

/** To be called inside a tap. Nothing is heard. */
export function wake(audio) {
  if (!audio.src && !audio.srcObject) audio.src = quiet(A_MOMENT);
  audio.play().catch(() => {}); // Refused now: the first real play finds out, and asks for a tap.
  audio.pause();
}
