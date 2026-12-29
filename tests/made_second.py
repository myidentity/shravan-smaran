"""A made-up second book beside the made-up nights (`made_night.py`): six lines from 10001, three cards from 10001, its own names, sheet and pictures. It has the key of the real second book, for a
line says its book by its number, and nothing of the real one's words.

Its first line takes longer in Kannada, as in the other books, and each of its numbers of a night, a part or a picture stands in the first book too: whoever leaves out the book is wrong.
"""

import json
import shutil
from dataclasses import replace

from PIL import Image

from book.about import SHEET
from book.books import BOOKS
from book.cards import SIDES, Card, cards_file, sound_file, write_cards
from book.night import NIGHT, times_file, write_json, write_lines
from book.one_night import called_file
from book.reading import Night
from tests.made_night import SECONDS_A_LINE, _tone, night_in, starts_in
from tests.made_pictures import SIZE, pictures_file, table_for

KEY, NUMBER = "hungry_stones", 2
SECOND_FIRST, SECOND_LAST, SECOND_PART = 10001, 10006, 1
LATER_IN_SECOND = {"kn": 3.5}
COLOURS_OF_THE_SECOND = {"01": (250, 120, 200), "02": (130, 20, 130), "03": (20, 200, 200), "04": (90, 90, 90)}
SECOND_LINES = {
    "bn": {
        10001: "ট্রেন আসিতে দেরি ছিল।", 10002: "সে একা একটি শাদা বাড়িতে থাকিত।", 10003: "করিম খাঁ বলিল, ওখানে রাত্রে থাকিবেন না।",
        10004: "সিঁড়িতে পায়ের শব্দ হইল।", 10005: "সে ফিরিয়া দেখিল।", 10006: "কেহ নাই।",
    },
    "en": {
        10001: "The train was late.", 10002: "He lived alone in a white house by the river.", 10003: "Karim Khan said: do not sleep there.",
        10004: "There were steps on the stair.", 10005: "He turned round.", 10006: "There was nobody.",
    },
    "kn": {
        10001: "ರೈಲು ತಡವಾಗಿತ್ತು.", 10002: "ಅವನು ನದಿಯ ಬಳಿಯ ಬಿಳಿ ಮನೆಯಲ್ಲಿ ಒಬ್ಬನೇ ಇದ್ದ.", 10003: "ಅಲ್ಲಿ ಮಲಗಬೇಡಿ ಎಂದು ಕರೀಮ್ ಖಾನ್ ಹೇಳಿದ.",
        10004: "ಮೆಟ್ಟಿಲ ಮೇಲೆ ಹೆಜ್ಜೆಯ ಸದ್ದು.", 10005: "ಅವನು ತಿರುಗಿ ನೋಡಿದ.", 10006: "ಯಾರೂ ಇರಲಿಲ್ಲ.",
    },
    "hi": {
        10001: "रेलगाड़ी को देर हो गई थी।", 10002: "वह नदी किनारे के सफ़ेद घर में अकेला रहता था।", 10003: "करीम ख़ाँ ने कहा, वहाँ मत सोइए।",
        10004: "सीढ़ियों पर क़दमों की आहट हुई।", 10005: "उसने मुड़कर देखा।", 10006: "कोई नहीं था।",
    },
}  # fmt: skip
SECOND_WHO = "He is a man who tells this in the train."
SECOND_CALLED = {"en": "The white house", "kn": "ಬಿಳಿ ಮನೆ", "hi": "सफ़ेद घर"}
SECOND_SHEET = 'The book is "Kshudhita Pashan". Its writer is Rabindranath Tagore.\n'
SECOND_CARDS = [
    {
        "number": 10001, "line": 10001, "drawing": "path", "dropped": False,
        "question": {"en": "What was late?", "kn": "ಏನು ತಡವಾಗಿತ್ತು?", "hi": "किसे देर हो गई थी?"}, "title": {"en": "The late train", "kn": "ತಡವಾದ ರೈಲು", "hi": "देर से आई गाड़ी"},
        "points": [{"en": "The train was late.", "kn": "ರೈಲು ತಡವಾಗಿತ್ತು.", "hi": "रेलगाड़ी को देर हो गई थी।"}],
    },
    {
        "number": 10002, "line": 10003, "drawing": "home", "dropped": False,
        "question": {"en": "What did Karim Khan say?", "kn": "ಕರೀಮ್ ಖಾನ್ ಏನು ಹೇಳಿದ?", "hi": "करीम ख़ाँ ने क्या कहा?"}, "title": {"en": "A warning", "kn": "ಒಂದು ಎಚ್ಚರಿಕೆ", "hi": "एक चेतावनी"},
        "points": [{"en": "Karim Khan told him not to sleep there.", "kn": "ಅಲ್ಲಿ ಮಲಗಬೇಡಿ ಎಂದ.", "hi": "करीम ख़ाँ ने कहा, वहाँ मत सोइए।"}],
    },
    {
        "number": 10003, "line": 10006, "drawing": "lamp", "dropped": False,
        "question": {"en": "Who stood behind him?", "kn": "ಅವನ ಹಿಂದೆ ಯಾರಿದ್ದರು?", "hi": "उसके पीछे कौन था?"}, "title": {"en": "The empty stair", "kn": "ಖಾಲಿ ಮೆಟ್ಟಿಲು", "hi": "सूनी सीढ़ी"},
        "points": [{"en": "Nobody was there.", "kn": "ಯಾರೂ ಇರಲಿಲ್ಲ.", "hi": "वहाँ कोई नहीं था।"}],
    },
]  # fmt: skip


def second_in(folder):
    """Its files, written into `folder`, and the book opened: everything that makes it be here."""
    texts, sounds = folder / "second-texts", folder / "second-sounds" / NIGHT
    texts.mkdir(parents=True)
    real = BOOKS[KEY]
    shutil.copy(real.folder / "names.json", texts / "names.json")  # Karim Khan among them
    for language, lines in SECOND_LINES.items():
        write_lines(texts / f"{NIGHT}.{language}.tsv", lines)
    (texts / f"{NIGHT}.who.txt").write_text(SECOND_WHO + "\n", encoding="utf-8")
    (texts / f"{NIGHT}.people.txt").write_text("Karim Khan\n", encoding="utf-8")
    (texts / SHEET).write_text(SECOND_SHEET, encoding="utf-8")
    called_file(texts, 1).write_text(json.dumps(SECOND_CALLED, ensure_ascii=False), encoding="utf-8")
    for place, language in enumerate(("en", "kn", "hi")):
        *begins, seconds = starts_in(language, len(SECOND_LINES["en"]), SECONDS_A_LINE, LATER_IN_SECOND)
        starts = {str(SECOND_FIRST + k): second for k, second in enumerate(begins)}
        write_json(times_file(language, SECOND_PART, texts), {"language": language, "part": SECOND_PART, "seconds": seconds, "starts": starts})
        _tone(sounds / language / f"part-{SECOND_PART}.m4a", seconds, 700 + 100 * place)
    _cards_in(texts, sounds)
    _pictures_in(texts)
    return Night(folder=texts, sounds=sounds, part=SECOND_PART, book=replace(real, folder=texts))


def _cards_in(texts, sounds):
    write_cards(cards_file(SECOND_PART, texts), [Card(**card) for card in SECOND_CARDS])
    for language in (one.name for one in sounds.iterdir()):
        for card in SECOND_CARDS:
            for side in SIDES:
                shutil.copy(sounds / language / f"part-{SECOND_PART}.m4a", sound_file(sounds, language, card["number"], side))


def _pictures_in(texts):
    write_json(pictures_file(SECOND_PART, texts), table_for(SECOND_FIRST, SECOND_LAST))  # the folder has the same name as Night One's of the first book
    colours_in(texts / "pictures", ("01", "02", "03"))  # so short a part has three


def colours_in(folder, names=tuple(COLOURS_OF_THE_SECOND)):
    """Its pictures, each of one colour. Their folder is called as the first book's is."""
    there = folder / table_for(SECOND_FIRST, SECOND_LAST)["folder"]
    there.mkdir(parents=True, exist_ok=True)
    for name in names:
        Image.new("RGB", SIZE, COLOURS_OF_THE_SECOND[name]).save(there / f"{name}.webp", lossless=True)


def two_books_in(folder, nights=2):
    """The made-up nights, with the made-up second book beside them."""
    first, second = night_in(folder / "first", nights), second_in(folder)
    return Night(folder=first.folder, sounds=first.sounds, part=first.part, beside=(second,))
