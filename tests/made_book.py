"""A made-up second book for the tests: six sentences on three pages of a printing, seven lines from 10001, in a folder of the test's own."""

import json
from dataclasses import replace

from book.books import BOOKS, FIRST, OneNight, Printed, Taken
from book.night import write_json, write_lines
from book.printed import file_of

KEY = "hungry_stones"
LINES = range(10001, 10008)
LONG = "ক" * 40 + ", " + "খ" * 60 + "; " + "গ" * 70 + "।"  # 175 letters, and the semicolon stands nearer its middle than the comma
PAGES = {
    7: f"<noinclude>মাথা</noinclude>\ufeff{{{{কেন্দ্র|{{{{x-larger|বইয়ের নাম।}}}}}}}}\n\n\nরতন কলিকাতায় গেল। {LONG} সে তুলার মাশুল-<noinclude></noinclude>",
    8: "<noinclude>৮</noinclude>কালেক্টর ছিল। রতন মাশুল-কালেক্টরকে ডাকিল।\n\n{{gap}}নদীর জলে প্রতি-<noinclude></noinclude>",
    9: "<noinclude>৯</noinclude>বিম্ব পড়িল। তাহার পর রতন ঘুমাইল।\n{{nop}}\nএই কথা এখনো কেহ জানে না।",
}
WRITTEN = dict(
    zip(
        LINES,
        [
            "রতন কলিকাতায় গেল।", "ক" * 40 + ", " + "খ" * 60 + ";", "গ" * 70 + "।", "সে তুলার মাশুল-কালেক্টর ছিল।", "রতন মাশুল-কালেক্টরকে ডাকিল।",
            "নদীর জলে প্রতিবিম্ব পড়িল।", "তাহার পর রতন ঘুমাইল।",
        ],
    )
)  # fmt: skip
ENGLISH = {number: f"This is line {number}." for number in WRITTEN} | {10001: "Ratan went to Kolkata.", 10005: "Ratan called him.", 10007: "Ratan slept."}
KANNADA = {number: f"ಇದು ಸಾಲು {number}." for number in WRITTEN} | {10001: "ರತನ್ ಕೋಲ್ಕತ್ತಾಗೆ ಹೋದನು.", 10004: "ಅವನು ಸುಂಕ ವಸೂಲಿ ಮಾಡುತ್ತಿದ್ದನು.", 10005: "ರತನ್ ಸುಂಕದವನನ್ನು ಕರೆದನು.", 10007: "ರತನ್ ಮಲಗಿದನು."}
NAMES = [
    {"kind": "person", "spelled": {"bn": "রতন", "en": "Ratan", "kn": "ರತನ್"}, "stands_as": ["রতন"]},
    {"kind": "place", "spelled": {"bn": "কলিকাতা", "en": "Kolkata", "kn": "ಕೋಲ್ಕತ್ತಾ"}, "stands_as": ["কলিকাতা"]},
]


def a_second_book(folder):
    """The book itself, with nothing in its folder yet. The page's last sentence is not taken: nobody may be told it."""
    taken = Taken(first=2, last=7, line=10001, cut_into=7)
    printed = Printed("https://example.org/api", "বই", "পাতা:বই/{}", range(7, 10), "০১২৩৪৫৬৭৮৯")
    return replace(BOOKS[KEY], folder=folder, nights={1: OneNight(1, parts={1: taken.lines}, read=1, taken=taken)}, printed=printed)


def lay(monkeypatch, folder, *what):
    """Puts it into the table in the place of the real one, with those of its files that are named: "pages", "lines", "texts", "names"."""
    book = a_second_book(folder)
    monkeypatch.setitem(BOOKS, KEY, book)
    if "pages" in what:
        for number, page in PAGES.items():
            file_of(folder, number).parent.mkdir(exist_ok=True)
            file_of(folder, number).write_text(page, encoding="utf-8")
    if "lines" in what:
        write_lines(folder / "night-01.bn.tsv", WRITTEN)
    if "texts" in what:
        write_lines(folder / "night-01.en.tsv", ENGLISH)
        write_lines(folder / "night-01.kn.tsv", KANNADA)
    if "names" in what:
        write_json(folder / "names.json", NAMES)
    return book


def of_the_first():
    """Every file of the first book's folder, with what is in it: a test looks that nothing of it has changed."""
    return {path.relative_to(FIRST.folder): path.read_bytes() for path in FIRST.folder.rglob("*") if path.is_file()}


def wiki(asked):
    """MediaWiki's answer to one request for all pages, in an order of its own."""

    def get(api, titles):
        asked.append((api, titles))
        there = {"বই": '<pages index="বই" />'} | {f"পাতা:বই/{str(number).translate(str.maketrans('0123456789', '০১২৩৪৫৬৭৮৯'))}": page for number, page in PAGES.items()}
        pages = [{"title": title, "revisions": [{"revid": 70 + place, "timestamp": "then", "slots": {"main": {"content": text}}}]} for place, (title, text) in enumerate(there.items())]
        return json.loads(json.dumps({"query": {"pages": pages[::-1]}}))

    return get
