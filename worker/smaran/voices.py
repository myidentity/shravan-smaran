"""The voice of one side of a card, made when somebody has pressed "Read it to me": once, for all who hold the card."""

import asyncio
import base64
import logging

from book.languages import LANGUAGES
from book.prices import speech_cost
from book.sarvam import NO_RETRIES_BY_THE_KIT
from book.say import MODEL, request_for
from book.sound import samples_in, to_m4a
from server.smaran.sound import file_of
from worker.asking import asked

log = logging.getLogger(__name__)

SILENT = 30.0  # seconds after which the voice counts as failed
OURS_ALONE, FOLDER_OURS_ALONE = 0o600, 0o700  # a card may rest on what somebody asked in private

WANTED = """
SELECT card_sounds.*, question, title, points FROM card_sounds
JOIN card_texts ON card_texts.card = card_sounds.card AND card_texts.language = card_sounds.language
WHERE state = 'wanted' ORDER BY card_sounds.rowid LIMIT 1
"""


class Voices:
    """Makes one voice after another."""

    def __init__(self, db, client, purse):
        self._db, self._client, self._purse = db, client, purse

    async def next(self):
        """Makes the voice that was asked for first; False if none is wanted. One that failed is wanted again at the next press."""
        row = self._db.execute(WANTED).fetchone()
        if row is None:
            return False
        try:
            sound = await self._say(_words(row), LANGUAGES[row["language"]])
            await asyncio.to_thread(_keep, sound, file_of(self._db, row["word"]))
            state = "made"
        except Exception as problem:  # its text may hold the card's words, so only its kind is logged
            log.warning("no voice for card %s: %s", row["card"], type(problem).__name__)
            state = "failed"
        self._db.execute("UPDATE card_sounds SET state = ? WHERE word = ?", (state, row["word"]))
        return True

    async def _say(self, text, language):
        cost, request = speech_cost(len(text)), request_for(text, language)
        with self._purse.take(MODEL, cost) as entry:
            convert = self._client.text_to_speech.convert
            answer = await asyncio.wait_for(asked(lambda: convert(**request, request_options=NO_RETRIES_BY_THE_KIT)), SILENT)
            entry.settle(f"{len(text)} characters", cost)
        [sound] = answer.audios
        return base64.b64decode(sound)


def _words(row):
    """The question; or the title and the short lines. Never the quote."""
    if row["side"] == "question":
        return row["question"]
    title = row["title"] if row["title"].endswith((".", "?", "!")) else f"{row['title']}."
    return " ".join([title, *row["points"].split("\n")])


def _keep(sound, path):
    """Writes the file under another name first: under its own it is there whole or not at all."""
    path.parent.mkdir(mode=FOLDER_OURS_ALONE, exist_ok=True)
    half = path.with_name(f"half-{path.name}")
    try:
        to_m4a(samples_in(sound), half)
        half.chmod(OURS_ALONE)
        half.replace(path)
    finally:
        half.unlink(missing_ok=True)
