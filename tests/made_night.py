"""A made-up book of two nights for the tests. Night One: three lines nobody hears, then ten lines, each a second of a plain tone, but for the first
in Kannada, which takes longer. Night Two: eight lines more, whose first takes longer still in Kannada: whoever takes the seconds of one night, or of one language, for another's is wrong.

`night_in(folder)` writes their files just as `book.text` and `book.record` leave the real ones; `night_in(folder, nights=1)` is a book in which Night Two is not here.
"""

import json
import shutil
import subprocess

from book.about import SHEET
from book.cut import FOLDER
from book.night import NIGHT, times_file, write_json, write_lines
from book.one_night import called_file
from book.reading import Night
from tests.made_cards import cards_in, cards_of_two_in
from tests.made_evening import evening_in
from tests.made_pictures import pictures_in

FIRST, LAST, PART = 4, 13, 2
SECONDS_A_LINE = 1.0
LATER = {"kn": 1.5}  # lines: the Kannada takes so much longer over its first, so each after it begins later than the English one that follows
TWO, TWO_FIRST, TWO_LAST, TWO_PART = "night-02", 14, 21, 1
LATER_IN_TWO = {"kn": 2.5}
UNHEARD = {"en": 2, "mr": 3}  # line 2 has neither Kannada nor Hindi, line 3 not even English

LINES = {
    "mr": {n: f"ओळ {n} मराठी." for n in range(1, LAST + 1)},
    "en": {
        1: "Once there was a well behind the house.",
        2: "Nobody drank from it.",
        4: "Shyam found a brass key.",
        5: "He hid it under the mat.",
        6: "His mother saw the mat had moved.",
        7: "She said nothing.",
        8: "That night it rained.",
        9: "The well filled to the brim.",
        10: "Shyam asked what the key was for.",
        11: "Mother laughed.",
        12: "It opens the well, she said.",
        13: "And they drank.",
    },
    "kn": {
        1: "ಮನೆಯ ಹಿಂದೆ ಒಂದು ಬಾವಿ ಇತ್ತು.",
        4: "ಶ್ಯಾಮನಿಗೆ ಒಂದು ಹಿತ್ತಾಳೆಯ ಕೀಲಿ ಸಿಕ್ಕಿತು.",
        5: "ಅದನ್ನು ಚಾಪೆಯ ಕೆಳಗೆ ಬಚ್ಚಿಟ್ಟ.",
        6: "ಚಾಪೆ ಸರಿದಿರುವುದನ್ನು ತಾಯಿ ನೋಡಿದಳು.",
        7: "ಅವಳು ಏನೂ ಹೇಳಲಿಲ್ಲ.",
        8: "ಆ ರಾತ್ರಿ ಮಳೆ ಬಂತು.",
        9: "ಬಾವಿ ತುಂಬಿ ಬಂತು.",
        10: "ಕೀಲಿ ಯಾವುದಕ್ಕೆ ಎಂದು ಶ್ಯಾಮ ಕೇಳಿದ.",
        11: "ತಾಯಿ ನಕ್ಕಳು.",
        12: "ಅದು ಬಾವಿಯನ್ನು ತೆರೆಯುತ್ತದೆ ಎಂದಳು.",
        13: "ಅವರು ನೀರು ಕುಡಿದರು.",
    },
    "hi": {
        1: "घर के पीछे एक कुआँ था।",
        4: "श्याम को पीतल की एक चाबी मिली।",
        5: "उसने उसे चटाई के नीचे छिपा दिया।",
        6: "माँ ने देखा कि चटाई खिसकी हुई है।",
        7: "उसने कुछ नहीं कहा।",
        8: "उस रात बारिश हुई।",
        9: "कुआँ ऊपर तक भर गया।",
        10: "श्याम ने पूछा, चाबी किस काम की है।",
        11: "माँ हँस पड़ी।",
        12: "वह बोली, इससे कुआँ खुलता है।",
        13: "और उन्होंने पानी पिया।",
    },
    "te": {n: f"వాక్యం {n}." for n in range(1, LAST + 1)},
}
LINES_OF_TWO = {
    "mr": {n: f"ओळ {n} मराठी." for n in range(TWO_FIRST, TWO_LAST + 1)},
    "en": {
        14: "The next year a lamp stood on the hill.",
        15: "Bhika rowed them out at dusk.",
        16: "The lamp turned red, and then dark.",
        17: "A child in the boat cried.",
        18: "Mother took it in her arms.",
        19: "The child slept.",
        20: "Shyam asked why she had done it.",
        21: "Because it cried, she said.",
    },
    "kn": {
        14: "ಮುಂದಿನ ವರ್ಷ ಗುಡ್ಡದ ಮೇಲೆ ಒಂದು ದೀಪ ನಿಂತಿತ್ತು.",
        15: "ಸಂಜೆ ಭಿಕಾ ಅವರನ್ನು ದೋಣಿಯಲ್ಲಿ ಕರೆದೊಯ್ದ.",
        16: "ದೀಪ ಕೆಂಪಾಯಿತು, ಆಮೇಲೆ ಆರಿತು.",
        17: "ದೋಣಿಯಲ್ಲಿ ಒಂದು ಮಗು ಅತ್ತಿತು.",
        18: "ತಾಯಿ ಅದನ್ನು ಎತ್ತಿಕೊಂಡಳು.",
        19: "ಮಗು ಮಲಗಿತು.",
        20: "ಹಾಗೆ ಏಕೆ ಮಾಡಿದೆ ಎಂದು ಶ್ಯಾಮ ಕೇಳಿದ.",
        21: "ಅದು ಅಳುತ್ತಿತ್ತು, ಅದಕ್ಕೆ ಎಂದಳು.",
    },
    "hi": {
        14: "अगले साल पहाड़ी पर एक दीया खड़ा था।",
        15: "साँझ को भिका उन्हें नाव में ले गया।",
        16: "दीया लाल हुआ, फिर बुझ गया।",
        17: "नाव में एक बच्चा रोया।",
        18: "माँ ने उसे गोद में उठा लिया।",
        19: "बच्चा सो गया।",
        20: "श्याम ने पूछा, तुमने ऐसा क्यों किया।",
        21: "माँ बोली, क्योंकि वह रो रहा था।",
    },
    "te": {n: f"వాక్యం {n}." for n in range(TWO_FIRST, TWO_LAST + 1)},
}
WHO_IN_TWO = "Bhika is a boatman."
CALLED = {"en": "The lamp on the hill", "kn": "ಗುಡ್ಡದ ದೀಪ", "hi": "पहाड़ी का दीया"}
WITH_SOUND = ("en", "kn", "hi")
WHO = "Shyam is a boy. Mother is his mother."


def starts_in(language, lines, seconds_a_line, later=LATER):
    """The second at which each of so many lines starts in this language's sound, and with them where the sound ends."""
    later = later.get(language, 0)
    return [0.0, *(round((k + later) * seconds_a_line, 2) for k in range(1, lines + 1))]


def night_in(folder, nights=2):
    """The made-up book, written into `folder` and opened."""
    texts, sounds = folder / "texts", folder / "sounds"
    texts.mkdir(parents=True)
    for language, lines in LINES.items():
        write_lines(texts / f"{NIGHT}.{language}.tsv", lines)
    (texts / f"{NIGHT}.who.txt").write_text(WHO + "\n", encoding="utf-8")
    shutil.copy(FOLDER / SHEET, texts / SHEET)  # the real one: what a model is given of the book is looked at in the tests
    (texts / f"{NIGHT}.people.txt").write_text("Shyam\n", encoding="utf-8")
    for place, language in enumerate(WITH_SOUND):
        *begins, seconds = starts_in(language, LAST - FIRST + 1, SECONDS_A_LINE)
        starts = {str(FIRST + k): second for k, second in enumerate(begins)}
        write_json(times_file(language, PART, texts), {"language": language, "part": PART, "seconds": seconds, "starts": starts})
        _tone(sounds / language / f"part-{PART}.m4a", seconds, 300 + 100 * place)
    cards_in(texts, sounds, PART)
    pictures_in(texts, PART, FIRST, LAST)
    evening_in(texts, PART)
    if nights == 2:
        _night_two_in(texts, sounds.with_name(TWO))
    return Night(folder=texts, sounds=sounds, part=PART)


def _night_two_in(texts, sounds):
    """Everything of it that makes it be here (`book/one_night.py`, `missing`)."""
    for language, lines in LINES_OF_TWO.items():
        write_lines(texts / f"{TWO}.{language}.tsv", lines)
    (texts / f"{TWO}.who.txt").write_text(WHO_IN_TWO + "\n", encoding="utf-8")
    (texts / f"{TWO}.people.txt").write_text("Shyam\nBhika\n", encoding="utf-8")
    called_file(texts, 2).write_text(json.dumps(CALLED, ensure_ascii=False), encoding="utf-8")
    for place, language in enumerate(WITH_SOUND):
        *begins, seconds = starts_in(language, TWO_LAST - TWO_FIRST + 1, SECONDS_A_LINE, LATER_IN_TWO)
        starts = {str(TWO_FIRST + k): second for k, second in enumerate(begins)}
        write_json(times_file(language, TWO_PART, texts, 2), {"language": language, "part": TWO_PART, "seconds": seconds, "starts": starts})
        _tone(sounds / language / f"part-{TWO_PART}.m4a", seconds, 350 + 100 * place)
    cards_of_two_in(texts, sounds, TWO_PART)
    pictures_in(texts, TWO_PART, TWO_FIRST, TWO_LAST, night=2)


def _tone(path, seconds, hertz):
    path.parent.mkdir(parents=True)
    source = f"sine=frequency={hertz}:duration={seconds}"
    subprocess.run(
        ["ffmpeg", "-v", "error", "-f", "lavfi", "-i", source, "-c:a", "aac", "-movflags", "+faststart", str(path)],
        check=True,
    )
