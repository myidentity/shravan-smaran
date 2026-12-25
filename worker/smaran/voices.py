"""One side of a card, said aloud and kept as a file."""

import asyncio
import base64

from book.languages import LANGUAGES
from book.prices import speech_cost
from book.sarvam import NO_RETRIES_BY_THE_KIT
from book.say import MODEL, request_for
from book.sound import samples_in, to_m4a
from worker.asking import asked

SILENT = 30.0  # seconds after which the voice counts as failed


async def say_into(path, text, language, client, purse):
    """Svaram says the text; the sound is at `path` whole, or not at all. `purse.take(product, most)` is as in `worker.asking`. Raises what goes wrong."""
    sound = await _said(text, LANGUAGES[language], client, purse)
    await asyncio.to_thread(_keep, sound, path)


async def _said(text, language, client, purse):
    cost, request = speech_cost(len(text)), request_for(text, language)
    with purse.take(MODEL, cost) as entry:
        convert = client.text_to_speech.convert
        answer = await asyncio.wait_for(asked(lambda: convert(**request, request_options=NO_RETRIES_BY_THE_KIT)), SILENT)
        entry.settle(f"{len(text)} characters", cost)
    [sound] = answer.audios
    return base64.b64decode(sound)


def _keep(sound, path):
    """Written under another name first: under its own it is there whole or not at all."""
    path.parent.mkdir(parents=True, exist_ok=True)
    half = path.with_name(f"half-{path.name}")
    try:
        to_m4a(samples_in(sound), half)
        half.replace(path)
    finally:
        half.unlink(missing_ok=True)
