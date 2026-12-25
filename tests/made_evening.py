"""What the three say at the open evening of the made-up night. The second turn tells something the night does not have; the file does not say so."""

import json

from book.evening import evening_file

FROM = 11
TURNS = [
    {"who": "Leela", "said": {"en": "There was a well at my aunt's house too.", "kn": "ನನ್ನ ಅತ್ತೆಯ ಮನೆಯಲ್ಲೂ ಒಂದು ಬಾವಿ ಇತ್ತು."}, "seconds": {"en": 0.4, "kn": 0.4}},
    {"who": "Dev", "said": {"en": "Shyam hid the key in the well.", "kn": "ಶ್ಯಾಮ ಕೀಲಿಯನ್ನು ಬಾವಿಯಲ್ಲಿ ಬಚ್ಚಿಟ್ಟ."}, "seconds": {"en": 0.4, "kn": 0.4}},
    {"who": "Arun", "said": {"en": "I think his mother knew it all along.", "kn": "ಅವನ ತಾಯಿಗೆ ಮೊದಲೇ ಗೊತ್ತಿತ್ತು ಅನಿಸುತ್ತದೆ."}, "seconds": {"en": 0.4, "kn": 0.4}},
]


def evening_in(folder, part):
    """Writes the file beside the made-up texts. Every ready language needs its words, so Hindi has some too."""
    turns = [{**turn, "said": turn["said"] | {"hi": "पंक्ति।"}} for turn in TURNS]
    evening_file(part, folder).write_text(json.dumps({"from": FROM, "turns": turns}, ensure_ascii=False), encoding="utf-8")
