"""The voices of the three: each turn said aloud once in each language and kept as a file beside the part's sound. None of them is Svaram's."""

import asyncio
import base64
import json

from book.evening import PLAYED, turn_sound
from book.languages import LANGUAGES
from book.prices import speech_cost
from book.sarvam import NO_RETRIES_BY_THE_KIT, Plain
from book.say import MODEL, VOICE, request_for, seconds_of
from book.sound import samples_in, to_m4a
from worker.asking import asked

SILENT = 30.0  # seconds after which the voice counts as failed
VOICES = {"Leela": "roopa_en_conversational", "Arun": "shubh_en_narration_gentle", "Dev": "dev_en_conversational"}  # the same in every language, as Svaram's
LONGEST = 8.0  # seconds of a turn


async def say_them(waiting, night, told, file, client, purse):
    """Makes the sound of each (turn, language), and writes its seconds into the file. One that is too long is kept nowhere: its words must be fewer."""
    for turn, language in waiting:
        sound = await _said(turn.said[language], language, VOICES[PLAYED[turn.who - 1]], client, purse)
        seconds, _ = seconds_of(sound)
        if seconds > LONGEST:
            raise Plain(f"Turn {turn.number} lasts {seconds:.1f} seconds in {language}, and {LONGEST:.0f} are the most: it needs fewer words.")
        path = turn_sound(night.sounds, language, turn.number)
        path.parent.mkdir(parents=True, exist_ok=True)
        half = path.with_name(f"half-{path.name}")
        try:
            await asyncio.to_thread(to_m4a, samples_in(sound), half)
            half.replace(path)
        finally:
            half.unlink(missing_ok=True)
        told["turns"][turn.number - 1].setdefault("seconds", {})[language] = round(seconds, 2)
        file.write_text(json.dumps(told, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")


async def _said(text, language, voice, client, purse):
    if voice == VOICE:
        raise Plain("None of the three has Svaram's voice.")
    cost, request = speech_cost(len(text)), request_for(text, LANGUAGES[language]) | {"speaker": voice}
    with purse.take(MODEL, cost) as entry:
        convert = client.text_to_speech.convert
        answer = await asyncio.wait_for(asked(lambda: convert(**request, request_options=NO_RETRIES_BY_THE_KIT)), SILENT)
        entry.settle(f"{len(text)} characters", cost)
    [sound] = answer.audios
    return base64.b64decode(sound)
