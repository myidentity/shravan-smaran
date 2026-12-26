"""Sound as numbers: cut the silence off a line, join lines into one file, and know where each line starts."""

import io
import subprocess
import tempfile
import wave
from array import array
from pathlib import Path

from book.sarvam import Plain

RATE = 24000  # samples a second, one channel, 16 bits: what Sarvam returns
GAP_SECONDS = 0.35  # between two lines

WINDOW = RATE // 100  # 10 ms
QUIET = 330  # a window whose loudest sample stays under this (1% of full loudness) is silence
KEPT_BEFORE, KEPT_AFTER = 2, 6  # windows of quiet left at each end, so that no word is clipped
M4A_BITS_A_SECOND = "64k"


def samples_in(sound):
    """The samples of a WAV given as bytes."""
    with wave.open(io.BytesIO(sound), "rb") as opened:
        if (opened.getnchannels(), opened.getsampwidth(), opened.getframerate()) != (1, 2, RATE):
            raise Plain(f"A WAV of one channel, 16 bits and {RATE} Hz was expected.")
        return array("h", opened.readframes(opened.getnframes()))


def wav(samples):
    buffer = io.BytesIO()
    with wave.open(buffer, "wb") as made:
        made.setnchannels(1)
        made.setsampwidth(2)
        made.setframerate(RATE)
        made.writeframes(samples.tobytes())
    return buffer.getvalue()


def trimmed(samples):
    """The samples without the silence before the first and after the last sound."""
    windows = range(0, len(samples), WINDOW)

    def loud(start):
        window = samples[start : start + WINDOW]
        return max(max(window), -min(window)) >= QUIET

    first = next((start for start in windows if loud(start)), None)
    if first is None:
        raise ValueError("only silence")
    last = next(start for start in reversed(windows) if loud(start))
    return samples[max(first - KEPT_BEFORE * WINDOW, 0) : last + (1 + KEPT_AFTER) * WINDOW]


def join(lines, seconds=GAP_SECONDS):
    """All lines in one, with a gap of so many `seconds` between them, and the second at which each starts: the lengths added up."""
    gap = array("h", bytes(2 * round(seconds * RATE)))
    whole, starts = array("h"), []
    for line in lines:
        if whole:
            whole += gap
        starts.append(len(whole) / RATE)
        whole += line
    return whole, starts


def _ffmpeg(*arguments):
    try:
        done = subprocess.run(["ffmpeg", "-v", "error", "-y", *map(str, arguments)], capture_output=True)
    except FileNotFoundError:
        raise Plain("ffmpeg is needed to make the sound files, and it was not found on this machine.") from None
    if done.returncode != 0:
        raise Plain(f"ffmpeg could not do its work: {done.stderr.decode(errors='replace').strip()[:200]}")
    return done.stdout


def to_m4a(samples, path):
    """One .m4a: a browser finds a second in it exactly, and can play it without fetching it whole."""
    with tempfile.TemporaryDirectory() as folder:
        source = Path(folder) / "whole.wav"
        source.write_bytes(wav(samples))
        _ffmpeg("-i", source, "-c:a", "aac", "-b:a", M4A_BITS_A_SECOND, "-movflags", "+faststart", path)


def decode(path):
    """The samples of a sound file, as a player would hear them."""
    return array("h", _ffmpeg("-i", path, "-f", "s16le", "-ac", "1", "-ar", RATE, "-"))
