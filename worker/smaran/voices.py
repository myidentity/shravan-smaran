"""The sides of a card, each said aloud once and kept as a file."""

import asyncio
import base64
from dataclasses import dataclass
from functools import partial
from pathlib import Path

from book.cards import SIDES, sound_file
from book.languages import LANGUAGES
from book.prices import speech_cost
from book.sarvam import NO_RETRIES_BY_THE_KIT, NotBilled
from book.say import MODEL, request_for
from book.sound import samples_in, to_m4a
from worker.asking import OutOfMoney, asked
from worker.smaran.at_once import at_once

SILENT = 30.0  # seconds after which the voice counts as failed
ENDS = (".", "?", "!", "।")  # after these the voice pauses
QUOTES = "'\"’”"


@dataclass(frozen=True)
class Side:
    """One side of one card in one language, and where its sound lies."""

    number: int
    side: str
    language: str
    text: str
    path: Path


def to_be_said(night, languages=None):
    """Every side of the cards that are given that has no sound yet, in these languages; where none are named, in every one that can be chosen."""
    sides = []
    for card in night.cards():
        for side in SIDES:
            for language in languages or night.ready():
                path = sound_file(night.sounds, language, card.number, side)
                if not path.exists():
                    text = said_of(card, side, language, night.lines(language)[card.line])
                    sides.append(Side(card.number, side, language, text, path))
    return sides


def said_of(card, side, language, line):
    """The question; or the title, the points and `line`, the book's own sentence, each closed so that the voice pauses after it."""
    if side == "front":
        return card.question[language]
    return " ".join(_closed(text) for text in (card.title[language], *(point[language] for point in card.points), line))


def _closed(text):
    return text if text.rstrip(QUOTES).endswith(ENDS) else f"{text}."


async def say_them(sides, client, purse):
    """Makes the sounds of these; gives those that did not come. A refusal and the end of the money are raised."""
    came = await at_once([partial(_came, side, client, purse) for side in sides])
    return [side for side, there in zip(sides, came) if not there]


async def _came(side, client, purse):
    try:
        await say_into(side.path, side.text, side.language, client, purse)
    except (OutOfMoney, NotBilled):
        raise
    except Exception:  # silence, half a sound, something that is no sound: the others are made all the same
        return False
    return True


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
