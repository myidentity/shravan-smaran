"""Made-up cards of the made-up night (`made_night.py`), as `python -m worker.smaran.night` leaves the real ones: five that stood, one of them dropped
by whoever read them."""

import shutil

from book.cards import SIDES, Card, cards_file, sound_file, write_cards

CARDS = [
    {
        "number": 1, "line": 5, "drawing": "lamp", "dropped": False,
        "question": {"en": "Where did Shyam hide the key?", "kn": "ಶ್ಯಾಮ ಕೀಲಿಯನ್ನು ಎಲ್ಲಿ ಬಚ್ಚಿಟ್ಟ?", "hi": "श्याम ने चाबी कहाँ छिपाई?"},
        "title": {"en": "A hidden key", "kn": "ಬಚ್ಚಿಟ್ಟ ಕೀಲಿ", "hi": "छिपी हुई चाबी"},
        "points": [
            {"en": "Shyam hid the key under the mat.", "kn": "ಶ್ಯಾಮ ಕೀಲಿಯನ್ನು ಚಾಪೆಯ ಕೆಳಗೆ ಬಚ್ಚಿಟ್ಟ.", "hi": "श्याम ने चाबी चटाई के नीचे छिपाई।"},
            {"en": "Shyam’s mother saw that the mat had moved.", "kn": "ಚಾಪೆ ಸರಿದಿರುವುದನ್ನು ಶ್ಯಾಮನ ತಾಯಿ ನೋಡಿದಳು.", "hi": "श्याम की माँ ने देखा कि चटाई खिसकी हुई है।"},
        ],
    },
    {
        "number": 2, "line": 7, "drawing": "book", "dropped": True,
        "question": {"en": "What did Shyam’s mother say?", "kn": "ಶ್ಯಾಮನ ತಾಯಿ ಏನು ಹೇಳಿದಳು?", "hi": "श्याम की माँ ने क्या कहा?"},
        "title": {"en": "A loud word", "kn": "ಜೋರು ಮಾತು", "hi": "ऊँची आवाज़"},
        "points": [{"en": "Shyam’s mother shouted.", "kn": "ಶ್ಯಾಮನ ತಾಯಿ ಕೂಗಿದಳು.", "hi": "श्याम की माँ चिल्लाई।"}],
    },
    {
        "number": 3, "line": 9, "drawing": "rain", "dropped": False,
        "question": {"en": "What did the rain do that night?", "kn": "ಆ ರಾತ್ರಿ ಮಳೆ ಏನು ಮಾಡಿತು?", "hi": "उस रात बारिश ने क्या किया?"},
        "title": {"en": "The full well", "kn": "ತುಂಬಿದ ಬಾವಿ", "hi": "भरा हुआ कुआँ"},
        "points": [{"en": "The rain filled the well to the brim.", "kn": "ಮಳೆಯಿಂದ ಬಾವಿ ತುಂಬಿ ಬಂತು.", "hi": "बारिश से कुआँ ऊपर तक भर गया।"}],
    },
    {
        "number": 4, "line": 12, "drawing": "hands", "dropped": False,
        "question": {"en": "What was the key for?", "kn": "ಕೀಲಿ ಯಾವುದಕ್ಕೆ?", "hi": "चाबी किस काम की थी?"},
        "title": {"en": "Water behind a lock", "kn": "ಬೀಗದ ಹಿಂದಿನ ನೀರು", "hi": "ताले के पीछे पानी"},
        "points": [{"en": "The key opens the well.", "kn": "ಕೀಲಿ ಬಾವಿಯನ್ನು ತೆರೆಯುತ್ತದೆ.", "hi": "चाबी से कुआँ खुलता है।"}],
    },
    {
        "number": 5, "line": 13, "drawing": "home", "dropped": False,
        "question": {"en": "What did they do at last?", "kn": "ಕೊನೆಗೆ ಅವರು ಏನು ಮಾಡಿದರು?", "hi": "आख़िर में उन्होंने क्या किया?"},
        "title": {"en": "They drank", "kn": "ಅವರು ಕುಡಿದರು", "hi": "उन्होंने पिया"},
        "points": [{"en": "Shyam and Shyam’s mother drank.", "kn": "ಶ್ಯಾಮ ಮತ್ತು ಶ್ಯಾಮನ ತಾಯಿ ನೀರು ಕುಡಿದರು.", "hi": "श्याम और उसकी माँ ने पानी पिया।"}],
    },
]  # fmt: skip


CARDS_OF_TWO = [
    {
        "number": 11, "line": 15, "drawing": "path", "dropped": False,
        "question": {"en": "Who rowed them out?", "kn": "ಅವರನ್ನು ದೋಣಿಯಲ್ಲಿ ಯಾರು ಕರೆದೊಯ್ದರು?", "hi": "उन्हें नाव में कौन ले गया?"},
        "title": {"en": "Out at dusk", "kn": "ಸಂಜೆಯ ದೋಣಿ", "hi": "साँझ की नाव"},
        "points": [{"en": "Bhika rowed the boat.", "kn": "ಭಿಕಾ ದೋಣಿ ನಡೆಸಿದ.", "hi": "भिका ने नाव चलाई।"}],
    },
    {
        "number": 12, "line": 16, "drawing": "lamp", "dropped": False,
        "question": {"en": "What did the lamp do?", "kn": "ದೀಪ ಏನು ಮಾಡಿತು?", "hi": "दीये को क्या हुआ?"},
        "title": {"en": "Red, then dark", "kn": "ಕೆಂಪು, ಆಮೇಲೆ ಕತ್ತಲೆ", "hi": "लाल, फिर अँधेरा"},
        "points": [{"en": "The lamp turned red.", "kn": "ದೀಪ ಕೆಂಪಾಯಿತು.", "hi": "दीया लाल हो गया।"}],
    },
    {
        "number": 13, "line": 18, "drawing": "hands", "dropped": False,
        "question": {"en": "What did Shyam’s mother do with the child?", "kn": "ಶ್ಯಾಮನ ತಾಯಿ ಮಗುವನ್ನು ಏನು ಮಾಡಿದಳು?", "hi": "श्याम की माँ ने बच्चे के साथ क्या किया?"},
        "title": {"en": "In her arms", "kn": "ಅವಳ ತೋಳಲ್ಲಿ", "hi": "उसकी गोद में"},
        "points": [{"en": "Shyam’s mother took the child in her arms.", "kn": "ಶ್ಯಾಮನ ತಾಯಿ ಮಗುವನ್ನು ಎತ್ತಿಕೊಂಡಳು.", "hi": "श्याम की माँ ने बच्चे को गोद में उठाया।"}],
    },
]  # fmt: skip


def cards_of_two_in(texts, sounds, part):
    """The three of Night Two, whose numbers go on after Night One's, and every side of them said aloud: else the night would not be here."""
    write_cards(cards_file(part, texts, night=2), [Card(**card) for card in CARDS_OF_TWO])
    for language in (one.name for one in sounds.iterdir()):
        for card in CARDS_OF_TWO:
            for side in SIDES:
                shutil.copy(sounds / language / f"part-{part}.m4a", sound_file(sounds, language, card["number"], side))


def cards_in(texts, sounds, part):
    """The file beside the night's texts, and one sound: the front of the first card in English. Everything else has none."""
    write_cards(cards_file(part, texts), [Card(**card) for card in CARDS])
    front = sound_file(sounds, "en", 1, "front")
    front.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy(sounds / "en" / f"part-{part}.m4a", front)
