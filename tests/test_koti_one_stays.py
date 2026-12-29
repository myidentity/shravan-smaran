"""Nothing of the third book's first milestone changed when the second came: its lines in both languages, its times, its cards, who speaks and who is who, its pictures, and the pages it was cut from,
byte for byte, but for one word on one card that was put right later. Hindi came after both, in files of its own and in rows beside the others: these are taken away here, and what is left is what it was. What is the whole book's gained rows and lost none: `test_koti_pages.py`, `test_koti_names.py`, `test_koti_two_voices.py`."""

import hashlib
import json
import re

from book.books import BOOKS
from book.cards import load_cards

FOLDER = BOOKS["koti_chennaya"].folder
CARDS = "night-01.part-1.cards.json"
THE_BALLALA = {"ಬಲ್ಲಾಳನು ದೇಯಿಯನ್ನು ಏಕೆ ತುರ್ತಾಗಿ ಕರೆಸಿದನು?": "ನಾಯಕನು ದೇಯಿಯನ್ನು ಏಕೆ ತುರ್ತಾಗಿ ಕರೆಸಿದನು?", "ಬಲ್ಲಾಳ ದೇಯಿಯನ್ನು ಕರೆಸುತ್ತಾನೆ": "ನಾಯಕ ದೇಯಿಯನ್ನು ಕರೆಸುತ್ತಾನೆ"}  # as it stands: as it was
AS_THEY_WERE = "3fb515ad84df7b9267e794b6305d35df7faf51e3d4a8ee9ddae4e7b357367db1"  # of the name and the SHA-256 of each file


HINDI_BESIDE = re.compile(rb',\n\s*"hi": [^\n]*(?=\n)')  # the last row of its place, on one line
NOT_MADE = {"text": False, "sound": False, "minutes": None}


def files_of_the_first():
    typed = [f"source/typed/{name}.wikitext" for name in (*range(10, 15), "title")]
    pages = [f"source/page_{number:03d}.json" for number in range(1, 6)]
    return sorted([*typed, *pages, *(str(path.relative_to(FOLDER)) for path in (*FOLDER.glob("night-01.*"), *(FOLDER / "pictures" / "night-01").iterdir()) if ".hi." not in path.name)])


def as_it_was(name):
    """The bytes of a file without its Hindi, and with the two texts of that card as they were made."""
    text = (FOLDER / name).read_bytes()
    if name.endswith(".made.json"):
        said = json.loads(text)
        said["languages"]["hi"]["parts"]["1"] = NOT_MADE
        return (json.dumps(said, ensure_ascii=False, indent=1) + "\n").encode("utf-8")
    if name.endswith(".json") and "/" not in name:
        text = HINDI_BESIDE.sub(b"", text)
    if name == CARDS:
        for now, before in THE_BALLALA.items():
            assert text.count(f'"{now}"'.encode()) == 1, now
            text = text.replace(f'"{now}"'.encode(), f'"{before}"'.encode())
    return text


def test_every_file_of_the_first_milestone_is_what_it_was_but_for_one_word_on_one_card():
    files = files_of_the_first()
    said = "".join(f"{name} {hashlib.sha256(as_it_was(name)).hexdigest()}\n" for name in files)
    assert len(files) == 46 and hashlib.sha256(said.encode("utf-8")).hexdigest() == AS_THEY_WERE


def test_the_card_calls_him_what_the_book_calls_him():
    """The model had written "ನಾಯಕ" for "the chief", which reads as the hero of a story."""
    [card] = [card for card in load_cards(FOLDER / CARDS) if card.number == 20005]
    assert [card.question["kn"], card.title["kn"]] == list(THE_BALLALA) and (card.line, card.dropped) == (20023, False)
    assert "ನಾಯಕ" not in (FOLDER / CARDS).read_text(encoding="utf-8") + (FOLDER / "night-02.part-1.cards.json").read_text(encoding="utf-8")
