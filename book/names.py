"""The names of a book, written once in each script: finding them in a line, checking a spelling.

The names are in `names.json` in the book's folder; `book.find_names` made them. Whoever names no book means the first.
"""

import json
import re
from dataclasses import dataclass, field

from book.books import FIRST
from book.sarvam import Plain


def names_file(book=FIRST):
    return book.folder / "names.json"


NAMES_FILE = names_file()

LETTERS = r"\w\u0900-\u0963\u0970-\u0dff"  # letters, and the vowel signs that Python does not count as letters
JOINERS = re.compile("[\u200b-\u200d]")

VIRAMA, ANUSVARA, VISARGA, SIGN_U = 0x4D, 0x02, 0x03, 0x41  # the same places in every Indian script's block
FALLS_AWAY = {VIRAMA, ANUSVARA, VISARGA, SIGN_U}


@dataclass(frozen=True)
class Name:
    spelled: dict = field(hash=False)  # {"mr": ..., "en": ..., ...}
    stands_as: tuple = ()  # how the name begins in the text as it was written, where an ending changes it
    not_in: tuple = ()  # lines where the same letters are an ordinary word
    kind: str = ""


def load_names(path=NAMES_FILE):
    if not path.exists():
        raise Plain(f"There is no {path.name} yet: run book.find_names first.")
    return [
        Name(row["spelled"], tuple(row["stands_as"]), tuple(row.get("not_in", ())), row.get("kind", ""))
        for row in json.loads(path.read_text(encoding="utf-8"))
    ]


# Words that Kannada writes the same in every line of a book, as it does the names. Those of the first were chosen by hand, because the model had four words for the one aunt,
# and one for the boat and the steamer.
# They are given and looked for only while a text is made: they are everyday words, and whoever looks for names in an answer must not find them.
FIXED_WORDS = {
    (FIRST.key, "kn"): (
        Name({"mr": "आत्या", "kn": "ಅತ್ತೆ"}, ("आत्या",)),  # a father's sister
        Name({"mr": "वन्सं", "kn": "ಅತ್ತಿಗೆ"}, ("वन्सं",)),  # a husband's sister
        Name({"mr": "पडाव", "kn": "ದೋಣಿ"}, ("पडाव",), not_in=(407,)),  # the rowing boat; in line 407 somebody is seasick
        Name({"mr": "बोट", "kn": "ಹಡಗು"}, ("बोट",)),  # the steamer
        Name({"mr": "ओवी", "kn": "ಓವಿ"}, ("ओवी", "ओव्या")),  # the women's verse
    ),
    # For Hindi too the AI that wrote this code chose them: पड़ाव, which is the boat's own word, is what the app calls a milestone in Hindi.
    (FIRST.key, "hi"): (
        Name({"mr": "प्रदक्षिणा", "hi": "परिक्रमा"}, ("प्रदक्षिणा",)),  # a round of something holy
        Name({"mr": "वड", "hi": "बरगद"}, ("वडाला", "वडावर")),  # the banyan
        Name({"mr": "आत्या", "hi": "बुआ"}, ("आत्या",)),  # a father's sister
        Name({"mr": "वन्सं", "hi": "दीदी"}, ("वन्सं",)),  # what his mother calls her
        Name({"mr": "वन्संच्या", "hi": "ननद"}, ("वन्संच्या",)),  # what she is to his mother: a husband's sister
        Name({"mr": "पडाव", "hi": "नाव"}, ("पडाव",), not_in=(407,)),  # the rowing boat; in line 407 somebody is seasick
        Name({"mr": "बोट", "hi": "जहाज़"}, ("बोट",)),  # the steamer
        Name({"mr": "दीपस्तंभ", "hi": "दीपस्तंभ"}, ("दीपस्तंभ", "दीपगृह")),  # the lighthouse, as the part is called too
        Name({"mr": "ओवी", "hi": "ओवी"}, ("ओवी",)),  # the women's verse
        Name({"mr": "ओव्या", "hi": "ओवियाँ"}, ("ओव्या",)),  # and several
    ),
    ("hungry_stones", "kn"): (
        Name({"bn": "প্রাসাদ", "kn": "ಅರಮನೆ"}, ("প্রাসাদ",)),  # the palace, as the part is called too
        Name({"bn": "মাশুল", "kn": "ಸುಂಕ"}, ("মাশুল",)),  # the duty on cotton
        Name({"bn": "বৃহৎ ঘর", "kn": "ಸಭಾಂಗಣ"}, ("ঘরটি", "ঘরে"), not_in=(10038,)),  # the great hall, as the second part is called; in line 10038 it is his room
        Name({"bn": "দিলশুস্তা", "kn": "ಶುಸ್ತಾ"}, ("দিলশুস্তা",)),  # the river, where the printing has its name wrong: in line 10068
        Name({"bn": "শুস্কা", "kn": "ಶುಸ್ತಾ"}, ("শুস্কা",)),  # and in line 10071
        Name({"bn": "সোলার টুপি", "kn": "ಹ್ಯಾಟ್"}, ("সোলার টুপি", "সোলাটুপি")),  # his sun hat
        Name({"bn": "টম্‌টম্‌", "kn": "ಜಟಕಾ"}, ("টম্‌টম্‌",)),  # his cart
        Name({"bn": "ঝিল্লি", "kn": "ಜೀರುಂಡೆ"}, ("ঝিল্লি",)),  # crickets
        Name({"bn": "বারান্দা", "kn": "ವರಾಂಡ"}, ("বারান্দা",)),  # the veranda
        Name({"bn": "সারস", "kn": "ಸಾರಸ"}, ("সারস",)),  # the crane
    ),
    # Hindi shares many words with Bengali, and some of them mean something else there: झिल्ली is a thin skin.
    ("hungry_stones", "hi"): (
        Name({"bn": "প্রাসাদ", "hi": "महल"}, ("প্রাসাদ",)),  # the palace, as the part is called too
        Name({"bn": "মাশুল", "hi": "महसूल"}, ("মাশুল",)),  # the duty on cotton
        Name({"bn": "তুলা", "hi": "रुई"}, ("তুলার",)),  # cotton
        Name({"bn": "বৃহৎ ঘর", "hi": "हॉल"}, ("ঘরটি", "ঘরে"), not_in=(10038,)),  # the great hall, as the second part is called; in line 10038 it is his room
        Name({"bn": "দিলশুস্তা", "hi": "शुस्ता"}, ("দিলশুস্তা",)),  # the river, where the printing has its name wrong: in line 10068
        Name({"bn": "শুস্কা", "hi": "शुस्ता"}, ("শুস্কা",)),  # and in line 10071
        Name({"bn": "সোলার টুপি", "hi": "हैट"}, ("সোলার টুপি", "সোলাটুপি")),  # his sun hat
        Name({"bn": "টম্‌টম্‌", "hi": "टमटम"}, ("টম্‌টম্‌",)),  # his cart
        Name({"bn": "ঝিল্লি", "hi": "झींगुर"}, ("ঝিল্লি",)),  # crickets
    ),
    ("koti_chennaya", "hi"): (
        Name({"kn": "ದಂಡಿಗೆ", "hi": "पालकी"}, ("ದಂಡಿಗೆ",)),  # the palanquin
        Name({"kn": "ಬೋವಿ", "hi": "कहार"}, ("ಬೋವಿ",)),  # its bearers
        Name({"kn": "ಬೀಡು", "hi": "हवेली"}, ("ಬೀಡಿ",), not_in=(20076,)),  # the chief's great house; over line 20076 the model never used it, and it was put in by hand
        Name({"kn": "ಚಾವಡಿ", "hi": "बैठक"}, ("ಚಾವಡಿ",)),  # the open hall of a house, where guests sit
        Name({"kn": "ಬೈಲು", "hi": "मैदान"}, ("ಬೈಲ", "ಬೈಲಿ", "ಬೈಲು")),  # the open field: the one to play on, and those of the two villages
        Name({"kn": "ಜೋಯಿಸ", "hi": "ज्योतिषी"}, ("ಜೋಯಿಸ",)),  # the astrologer
        Name({"kn": "ಬಲ್ಲಾಯ", "hi": "ओझा"}, ("ಬಲ್ಲಾಯನ ",)),  # the diviner, who is no Ballala
        Name({"kn": "ಕಾಣಿಕೆ", "hi": "भेंट"}, ("ಕಾಣಿಕ",)),  # the gift, to a god or to the minister
        Name({"kn": "ಅಯ್ಯಾ", "hi": "साहब"}, ("ಅಯ್ಯಾ",)),  # how the two brothers call the minister
    ),
}


def names_for(language, book=FIRST):
    """What a text in this language must spell as it is given: the book's names, and its fixed words."""
    return [*load_names(names_file(book)), *FIXED_WORDS.get((book.key, language), ())]


def save_names(names, path=NAMES_FILE):
    rows = [
        {"kind": n.kind, "spelled": n.spelled, "stands_as": list(n.stands_as)} | ({"not_in": list(n.not_in)} if n.not_in else {})
        for n in names
    ]
    path.write_text(json.dumps(rows, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")


def found_in(number, line, names):
    """The names in one line of the text as it was written. A name stands at the start of a word; where two could, the longer one does."""
    forms = sorted(((form, name) for name in names for form in name.stands_as), key=lambda pair: -len(pair[0]))
    if not forms:
        return []
    pattern = f"(?<![{LETTERS}])(?:{'|'.join(re.escape(form) for form, _ in forms)})"
    whose = {form: name for form, name in reversed(forms)}
    found = [whose[match] for match in re.findall(pattern, line)]
    return [name for name in names if name in found and number not in name.not_in]


def lines_of(name, lines, names):
    return [number for number, line in lines.items() if name in found_in(number, line, names)]


def names_in(numbers, lines, names):
    """The names that stand in these lines of it, in the names file's order."""
    found = [name for number in numbers for name in found_in(number, lines[number], names)]
    return [name for name in names if name in found]


def stem(word, language):
    """What of a name stays when the language puts an ending on it."""
    while language != "en" and len(word) > 2 and ord(word[-1]) % 0x80 in FALLS_AWAY:
        word = word[:-1]
        if language == "ta" and word.endswith("ம"):
            word = word[:-1]
    return word


BETWEEN = r"[\s-]*"


def spelling_pattern(name, language):
    """The name as the names file spells it, with any ending; a compound may be written with a space or a hyphen."""
    parts = re.split(r"[\s-]+", JOINERS.sub("", name.spelled[language]))
    parts[-1] = stem(parts[-1], language)
    if language == "en":
        return re.compile(rf"\b{BETWEEN.join(re.escape(part) for part in parts)}", re.IGNORECASE)
    return re.compile(BETWEEN.join(re.escape(letter) for letter in "".join(parts)))


def spelled_wrong(number, text, language, marathi, names):
    """The first name of the author's line that is missing from its translation or spelled otherwise there, or None."""
    text = JOINERS.sub("", text)
    for name in found_in(number, marathi[number], names):
        if not spelling_pattern(name, language).search(text):
            return name
    return None
