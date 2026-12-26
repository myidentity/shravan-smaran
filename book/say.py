"""Say one sentence aloud in Svaram's voice: text and a language in, a 24 kHz WAV out.

    python -m book.say --lang en --out hello.wav "Shravan Smaran. Listen, remember."         (sends nothing)
    python -m book.say --lang en --out hello.wav "Shravan Smaran. Listen, remember." --yes   (sends, and costs)
"""

import argparse
import base64
import binascii
import io
import os
import sys
import time
import wave
from pathlib import Path

from book.languages import LANGUAGES
from book.prices import PRICES_READ_ON, SPEECH_RS_PER_1000_CHARACTERS, rupees, speech_cost
from book.sarvam import NO_RETRIES_BY_THE_KIT, ONCE_MORE, Plain, ask, client_from_environment, run_plainly, tell

MODEL = "bulbul:v4-flash"
VOICE = "aparna_en_companion"  # Svaram's voice, in every language, and the storyteller's
SAMPLE_RATE = 24000
CODEC = "wav"
MOST_CHARACTERS = 2500  # Sarvam's limit for one request


def request_for(text, language, voice=VOICE):
    """What is sent to Sarvam to have `text` spoken."""
    return {
        "text": text,
        "language_code": language.sarvam_code,
        "model": MODEL,
        "speaker": voice,
        "speech_sample_rate": SAMPLE_RATE,
        "output_audio_codec": CODEC,
    }


def seconds_of(sound):
    """The length and the sample rate of a WAV, read from the file itself."""
    try:
        with wave.open(io.BytesIO(sound), "rb") as opened:
            return opened.getnframes() / opened.getframerate(), opened.getframerate()
    except (wave.Error, EOFError):
        raise Plain("What Sarvam returned is not a WAV file that can be read, so nothing was written.") from None


def speak(client, request, sleep=time.sleep, waits=ONCE_MORE):
    """Send the request; return the sound as bytes."""
    answer = ask(lambda: client.text_to_speech.convert(**request, request_options=NO_RETRIES_BY_THE_KIT), sleep, waits)
    if len(answer.audios) != 1:
        raise Plain(f"Sarvam returned {len(answer.audios)} pieces of sound where one was expected.")
    try:
        return base64.b64decode(answer.audios[0])
    except binascii.Error:
        raise Plain("What Sarvam returned cannot be read as sound, so nothing was written.") from None


def check_writable(path):
    """Refuse a place that cannot be written, before anything is paid for."""
    nearest = path.parent
    while not nearest.exists() and nearest != nearest.parent:
        nearest = nearest.parent
    target = path if path.exists() else nearest
    if path.is_dir() or not nearest.is_dir() or not os.access(target, os.W_OK):
        raise Plain(f"{path} cannot be written: give --out the path of a file, in a folder you can write to.")


def _arguments(argv):
    parser = argparse.ArgumentParser(prog="python -m book.say", description="Say one sentence aloud in Svaram's voice.")
    parser.add_argument("text", help="the sentence to say")
    parser.add_argument("--lang", required=True, choices=list(LANGUAGES), help="the language the sentence is in")
    parser.add_argument("--out", required=True, type=Path, help="where the WAV file is written")
    parser.add_argument("--yes", action="store_true", help="really send it (this costs); without it nothing is sent")
    return parser.parse_args(argv)


def _say(args, env, make_client, sleep):
    request = request_for(args.text, LANGUAGES[args.lang])
    characters = len(request["text"])
    if not 1 <= characters <= MOST_CHARACTERS:
        raise Plain(f"One request takes 1 to {MOST_CHARACTERS:,} characters; this text has {characters:,}.")
    check_writable(args.out)
    tell(f"To Sarvam's text to speech: {request}")
    tell(
        f"{characters} characters, which cost {rupees(speech_cost(characters))} "
        f"(Rs {SPEECH_RS_PER_1000_CHARACTERS:.2f} per 1,000 characters, read {PRICES_READ_ON})."
    )
    if not args.yes:
        tell("Nothing was sent. Add --yes to send it.")
        return
    sound = speak(make_client(env), request, sleep)
    length, rate = seconds_of(sound)
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_bytes(sound)
    tell(f"Wrote {args.out}: {length:.2f} s at {rate} Hz.")


def main(argv=None, env=None, make_client=client_from_environment, sleep=time.sleep):
    args = _arguments(argv)
    env = os.environ if env is None else env
    return run_plainly(lambda: _say(args, env, make_client, sleep))


if __name__ == "__main__":
    sys.exit(main())
