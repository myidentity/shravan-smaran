"""The voices of a book: whose they are, and that nobody has another's."""

import json
import re
from pathlib import Path
from typing import get_args

import pytest
from sarvamai.types.text_to_speech_speaker import TextToSpeechSpeaker

from book.books import BOOKS, FIRST
from book.night import write_json
from book.sarvam import Plain
from book.say import VOICE
from book.voices import load_voices, voices_file
from tests.made_book import KEY, a_second_book
from worker.open_evening.voices import VOICES as OF_THE_EVENING

TELLER = {"voice": VOICE, "why": "."}
REPO = Path(__file__).parent.parent
SARVAMS = {name for one in get_args(TextToSpeechSpeaker) for name in get_args(one)}
A_VOICE = re.compile(rf"\b(?:{'|'.join(name for name in SARVAMS if '_' in name)})\b")


def test_a_book_without_the_file_has_the_storytellers_voice_alone(tmp_path):
    assert load_voices(a_second_book(tmp_path)) == {"teller": VOICE}


@pytest.mark.parametrize(
    ("said", "why"),
    [
        ({"teller": {"voice": "somebody_else", "why": "."}}, "storyteller"),
        ({"mother": {"voice": "a_low_voice", "why": "."}}, "storyteller"),
        ({"teller": TELLER, "mother": {"voice": VOICE, "why": "."}}, "mother and teller"),
        ({"teller": TELLER, "ram": {"voice": "one", "why": "."}, "boy": {"voice": "one", "why": "."}}, "boy and ram"),
        ({"teller": TELLER, "ram": {"voice": "one"}}, "why"),
    ],
)
def test_no_two_have_the_same_voice_and_the_storyteller_keeps_the_known_one(tmp_path, said, why):
    book = a_second_book(tmp_path)
    write_json(voices_file(book), said)
    with pytest.raises(Plain, match=why):
        load_voices(book)


def test_the_voices_of_the_first_book_are_sarvams_and_none_is_one_of_the_open_evenings():
    voices = load_voices(FIRST)
    assert set(voices) == {"teller", "mother", "shyam", "ram", "villager", "boy", "namdev", "rowers", "aunt"}
    assert set(voices.values()) <= SARVAMS and len(set(voices.values())) == len(voices)
    assert not set(voices.values()) & set(OF_THE_EVENING.values()), "whoever hears the evening after the book would hear Leela as the mother"


def test_the_others_are_heard_through_the_recorded_files_alone():
    """The worker, the server and the page ask for Svaram's voice and for those of the open evening's three, and know of no other."""
    files = [path for folder in ("worker", "server", "page") for path in sorted((REPO / folder).rglob("*")) if path.suffix in (".py", ".js", ".html", ".json")]
    asked = {str(path.relative_to(REPO)): set(A_VOICE.findall(text)) for path in files if A_VOICE.search(text := path.read_text(encoding="utf-8"))}
    assert len(files) > 150 and asked == {"worker/voice.py": {VOICE}, "worker/open_evening/voices.py": set(OF_THE_EVENING.values())}
    assert not [path for path in files if path.suffix == ".py" and re.search(r"book\.(voices|speaks|record)\b", path.read_text(encoding="utf-8"))]


def test_each_says_in_a_sentence_why_it_is_the_one():
    said = json.loads(voices_file(FIRST).read_text(encoding="utf-8"))
    assert all(set(one) == {"voice", "why"} and one["why"].endswith(".") and len(one["why"]) > 20 for one in said.values())


def test_the_second_book_keeps_its_one_voice_until_it_has_its_own_file():
    assert load_voices(BOOKS[KEY])["teller"] == VOICE
