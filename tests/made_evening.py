"""What the three say at the open evening of the made-up night. The second turn tells something the night does not have; the file does not say so."""

import json

from book.evening import evening_file

FROM = 11
TURNS = [
    {"who": "Leela", "said": {"en": "There was a well at my aunt's house too.", "kn": "ನನ್ನ ಅತ್ತೆಯ ಮನೆಯಲ್ಲೂ ಒಂದು ಬಾವಿ ಇತ್ತು.", "hi": "मेरी बुआ के घर में भी एक कुआँ था।"}, "seconds": {"en": 0.4, "kn": 0.4, "hi": 0.4}},
    {"who": "Dev", "said": {"en": "Shyam hid the key in the well.", "kn": "ಶ್ಯಾಮ ಕೀಲಿಯನ್ನು ಬಾವಿಯಲ್ಲಿ ಬಚ್ಚಿಟ್ಟ.", "hi": "श्याम ने चाबी कुएँ में छिपाई।"}, "seconds": {"en": 0.4, "kn": 0.4, "hi": 0.4}},
    {"who": "Arun", "said": {"en": "I think his mother knew it all along.", "kn": "ಅವನ ತಾಯಿಗೆ ಮೊದಲೇ ಗೊತ್ತಿತ್ತು ಅನಿಸುತ್ತದೆ.", "hi": "मुझे लगता है, उसकी माँ को सब पहले से पता था।"}, "seconds": {"en": 0.4, "kn": 0.4, "hi": 0.4}},
]


def evening_in(folder, part):
    """Writes the file beside the made-up texts."""
    evening_file(part, folder).write_text(json.dumps({"from": FROM, "turns": TURNS}, ensure_ascii=False), encoding="utf-8")
