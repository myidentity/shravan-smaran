"""Made-up cards of the made-up night (`made_night.py`), as `python -m worker.smaran.night` leaves the real ones: five that stood, one of them dropped
by whoever read them."""

import shutil

from book.cards import Card, cards_file, sound_file, write_cards

CARDS = [
    {
        "number": 1, "line": 5, "drawing": "lamp", "dropped": False,
        "question": {"en": "Where did Shyam hide the key?", "kn": "ಶ್ಯಾಮ ಕೀಲಿಯನ್ನು ಎಲ್ಲಿ ಬಚ್ಚಿಟ್ಟ?"},
        "title": {"en": "A hidden key", "kn": "ಬಚ್ಚಿಟ್ಟ ಕೀಲಿ"},
        "points": [
            {"en": "Shyam hid the key under the mat.", "kn": "ಶ್ಯಾಮ ಕೀಲಿಯನ್ನು ಚಾಪೆಯ ಕೆಳಗೆ ಬಚ್ಚಿಟ್ಟ."},
            {"en": "Shyam’s mother saw that the mat had moved.", "kn": "ಚಾಪೆ ಸರಿದಿರುವುದನ್ನು ಶ್ಯಾಮನ ತಾಯಿ ನೋಡಿದಳು."},
        ],
    },
    {
        "number": 2, "line": 7, "drawing": "book", "dropped": True,
        "question": {"en": "What did Shyam’s mother say?", "kn": "ಶ್ಯಾಮನ ತಾಯಿ ಏನು ಹೇಳಿದಳು?"},
        "title": {"en": "A loud word", "kn": "ಜೋರು ಮಾತು"},
        "points": [{"en": "Shyam’s mother shouted.", "kn": "ಶ್ಯಾಮನ ತಾಯಿ ಕೂಗಿದಳು."}],
    },
    {
        "number": 3, "line": 9, "drawing": "rain", "dropped": False,
        "question": {"en": "What did the rain do that night?", "kn": "ಆ ರಾತ್ರಿ ಮಳೆ ಏನು ಮಾಡಿತು?"},
        "title": {"en": "The full well", "kn": "ತುಂಬಿದ ಬಾವಿ"},
        "points": [{"en": "The rain filled the well to the brim.", "kn": "ಮಳೆಯಿಂದ ಬಾವಿ ತುಂಬಿ ಬಂತು."}],
    },
    {
        "number": 4, "line": 12, "drawing": "hands", "dropped": False,
        "question": {"en": "What was the key for?", "kn": "ಕೀಲಿ ಯಾವುದಕ್ಕೆ?"},
        "title": {"en": "Water behind a lock", "kn": "ಬೀಗದ ಹಿಂದಿನ ನೀರು"},
        "points": [{"en": "The key opens the well.", "kn": "ಕೀಲಿ ಬಾವಿಯನ್ನು ತೆರೆಯುತ್ತದೆ."}],
    },
    {
        "number": 5, "line": 13, "drawing": "home", "dropped": False,
        "question": {"en": "What did they do at last?", "kn": "ಕೊನೆಗೆ ಅವರು ಏನು ಮಾಡಿದರು?"},
        "title": {"en": "They drank", "kn": "ಅವರು ಕುಡಿದರು"},
        "points": [{"en": "Shyam and Shyam’s mother drank.", "kn": "ಶ್ಯಾಮ ಮತ್ತು ಶ್ಯಾಮನ ತಾಯಿ ನೀರು ಕುಡಿದರು."}],
    },
]  # fmt: skip


def cards_in(texts, sounds, part):
    """The file beside the night's texts, and one sound: the front of the first card in English. Everything else has none."""
    write_cards(cards_file(part, texts), [Card(**card) for card in CARDS])
    front = sound_file(sounds, "en", 1, "front")
    front.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy(sounds / "en" / f"part-{part}.m4a", front)
