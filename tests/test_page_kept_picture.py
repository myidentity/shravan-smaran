"""The picture of what she kept, as it is painted: how large it is, what stands on it, in which letters, and that all of it has room there. Asked of the page's own code."""

import re

import pytest

from book.cards import LONGEST
from tests.page_alone_browser import alone, browser, opens  # noqa: F401
from tests.page_browser import settle
from tests.page_kept_browser import PAINTS, longest

pytestmark = pytest.mark.browser
CODES = pytest.mark.parametrize("code", ["en", "kn"])
WORDS = {
    "en": {"head": "What I kept from it", "under": "Shyam’s Mother, Night One", "app": ["Shravan", "Smaran"]},
    "kn": {"head": "ನನ್ನ ನೆನಪಲ್ಲಿ ಉಳಿದದ್ದು", "under": "ಶ್ಯಾಮನ ತಾಯಿ, ರಾತ್ರಿ 1", "app": ["ಶ್ರವಣ", "ಸ್ಮರಣ"]},
}
SHORT = {
    "en": [{"title": "God sees all", "quote": "You will perform the round, those will be mine."}, {"title": "Banyan tree rounds", "quote": "In this vow, one must make 108 rounds of the banyan tree for three days."},
           {"title": "Shyam's heart melted", "quote": "My mother's words went deep into my mind."}],
    "kn": [{"title": "ದೇವರಿಗೆ ಎಲ್ಲವೂ ಕಾಣುತ್ತದೆ", "quote": "ನೀನು ಪ್ರದಕ್ಷಿಣೆ ಹಾಕುವೆ, ಅವು ನನ್ನದೇ ಆಗುತ್ತವೆ."}, {"title": "ಆಲದ ಮರದ ಪ್ರದಕ್ಷಿಣೆ", "quote": "ಈ ವ್ರತದಲ್ಲಿ ಮೂರು ದಿನಗಳ ಕಾಲ ಆ ವಟವೃಕ್ಷಕ್ಕೆ 108 ಪ್ರದಕ್ಷಿಣೆಗಳನ್ನು ಹಾಕಬೇಕಾಗುತ್ತದೆ."},
           {"title": "ಶ್ಯಾಮನ ಮನಸ್ಸು ಕರಗಿತು", "quote": "ಅಮ್ಮನ ಮಾತುಗಳು ನನ್ನ ಮನಸ್ಸಿನ ಆಳಕ್ಕೆ ನಾಟಿದವು."}],
}  # fmt: skip
MAKE = """async (what) => {
  const { makePicture } = await import("/page/js/kept/file.js");
  const { blob } = await makePicture(what);
  const image = new Image();
  image.src = URL.createObjectURL(blob);
  await image.decode();
  return { type: blob.type, bytes: blob.size, wide: image.naturalWidth, high: image.naturalHeight, painted: window.painted, start: [...new Uint8Array(await blob.slice(1, 4).arrayBuffer())] };
}"""
NAME = {"en": "Asha", "kn": "ಆಶಾ"}


@pytest.fixture
def made(opens):  # noqa: F811
    """made(code, cards, name) gives the file and what was painted on it."""
    page = opens(script=PAINTS)
    settle(page)

    def make(code, cards, name="", script=None):
        script and page.evaluate(script)
        page.evaluate("window.painted.length = 0")
        return page.evaluate(MAKE, {"cards": cards, "name": name, "words": WORDS[code], "language": code})

    make.page = page
    return make


def in_its_language(cards, code):
    return [{"title": card["title"][code], "quote": card["quote"][code]} for card in cards]


def on_the_picture(one, x, y):
    a, b, c, d, e, f = one["at"]
    return a * x + c * y + e, b * x + d * y + f


def cards_of(drawn):
    """Each card from the top down with the words that stand on it: ({x, y, right, foot, ...}, its words)."""
    papers = [card for card in drawn["cards"] if card["colour"].startswith("#")]
    found = [(card, [one for one in drawn["words"] if one["at"] == card["at"]]) for card in papers]
    return sorted(found, key=lambda one: on_the_picture(one[0], 0, 0)[1])


def corners(card):
    return [on_the_picture(card, x, y) for x in (card["x"], card["right"]) for y in (card["y"], card["foot"])]


def has_room(drawn):
    """Nothing runs out of its place: the words out of their card, a card out of the picture, into the next one, the tree's edge or the names; a name into the app's."""
    faults, before = [], 330
    for card, words in cards_of(drawn):
        for one in words:
            if one["x"] < card["x"] + 40 or one["x"] + one["wide"] > card["right"] - 40:
                faults.append(f"too wide for its card: {one['words']}")
            if one["y"] - 0.8 * one["size"] < card["y"] or one["y"] + 0.4 * one["size"] > card["foot"]:
                faults.append(f"out of its card: {one['words']}")
        for one, two in zip(words, words[1:], strict=False):
            if two["y"] - one["y"] < 1.05 * two["size"]:
                faults.append(f"over each other: {two['words']}")
        at = corners(card)
        if min(x for x, _ in at) < 20 or max(x for x, _ in at) > 1060:
            faults.append("a card is cut off at the side")
        top, foot = card["at"][5] + card["y"], card["at"][5] + card["foot"]
        if top < before:
            faults.append(f"a card lies over what is above it: {top} {before}")
        before = foot
    names = [one for one in drawn["words"] if one["at"] == [1, 0, 0, 1, 0, 0]]
    if before > 1470:
        faults.append(f"the last card lies over the names: {before}")
    for one in names:
        if one["x"] < 60 or one["x"] + one["wide"] > 1021:
            faults.append(f"out of the picture: {one['words']}")
    app = [one for one in names if one["ink"] == "#fff8ec" and one["y"] > 1490 and one["x"] > 700]
    hers = [one for one in names if one["y"] > 1490 and one not in app]
    if hers and hers[0]["x"] + hers[0]["wide"] > min(one["x"] for one in app) - 20:
        faults.append("her name runs into the app's")
    return faults


def sizes(drawn):
    """[the headline's letters, the sentence's]."""
    words = [one for _, some in cards_of(drawn) for one in some]
    return [max(one["size"] for one in words), min(one["size"] for one in words)]


def figures(drawn):
    """Whether the boy stands there, and the woman with the book."""
    return ["scale(.92)" in drawn["drawings"][0]["src"], any(one["wide"] == 331 for one in drawn["drawings"])]


@CODES
@pytest.mark.parametrize("many", [1, 2, 3])
def test_it_is_a_picture_of_1080_by_1620_and_of_one_megabyte_at_most(made, code, many):
    file = made(code, SHORT[code][:many], NAME[code])
    assert (file["type"], bytes(file["start"]), file["wide"], file["high"]) == ("image/png", b"PNG", 1080, 1620)
    assert 50_000 < file["bytes"] <= 1_000_000 and len(file["painted"]) == 1


def test_a_file_that_would_be_larger_is_made_anew_at_720_by_1080(made):
    """Not one of the real ones is: the canvas is made to give more."""
    heavy = """() => { const real = HTMLCanvasElement.prototype.toBlob;
      HTMLCanvasElement.prototype.toBlob = function (take, type) { real.call(this, (blob) => take(new Blob([blob, new Uint8Array(this.width === 1080 ? 1_000_000 : 0)], { type })), type); }; }"""
    file = made("en", SHORT["en"], "Asha", script=heavy)
    assert (file["wide"], file["high"]) == (720, 1080) and file["bytes"] <= 1_000_000
    first, second = file["painted"]
    assert [one["words"] for one in first["words"]] == [one["words"] for one in second["words"]]
    assert second["words"][0]["at"][0] == pytest.approx(2 / 3, abs=1e-3)


@CODES
def test_what_stands_on_it_in_the_letters_of_the_page_and_the_colours_of_the_light_look(made, code):
    drawn = made(code, SHORT[code], NAME[code])["painted"][0]
    assert [one["words"] for one in drawn["words"] if one["at"] == [1, 0, 0, 1, 0, 0]] == [WORDS[code]["head"], WORDS[code]["under"], *WORDS[code]["app"], NAME[code]]
    for card, (paper, words) in zip(SHORT[code], cards_of(drawn), strict=True):
        assert " ".join(one["words"] for one in words) == f"{card['title']} {card['quote']}", "its headline and the book's sentence, whole"
        assert paper["colour"] in ("#fff8ec", "#ffc94d", "#8fd6d0") and {one["ink"] for one in words} == {"#2b1033"}
        heads = [one for one in words if one["size"] == sizes(drawn)[0]]
        assert all(("Young Serif" if code == "en" else "Noto Serif Kannada") in one["font"] for one in heads)
        assert all("Tiro Kannada" in one["font"] for one in words if one not in heads)
    assert has_room(drawn) == []


@CODES
def test_every_drawing_is_there_with_a_size_of_its_own(made, code):
    drawn = made(code, SHORT[code], NAME[code])["painted"][0]
    assert [(one["wide"], one["high"]) for one in drawn["drawings"]] == [(1080, 1620), (1080, 360), (331, 381)]
    for one in drawn["drawings"]:
        assert one["ready"] and one["own"] == [one["wide"], one["high"]]
        assert "var(" not in one["src"] and "class=" not in one["src"], "a canvas knows nothing of the page's style"


@pytest.mark.parametrize(("code", "many", "first"), [("en", 3, [64, 46]), ("en", 2, [74, 52]), ("en", 1, [92, 62]), ("kn", 3, [60, 44]), ("kn", 2, [70, 49]), ("kn", 1, [84, 58])])
def test_short_words_stand_in_the_largest_letters_with_both_figures(made, code, many, first):
    drawn = made(code, SHORT[code][:many], NAME[code])["painted"][0]
    assert sizes(drawn) == first and figures(drawn) == [True, True]
    assert has_room(drawn) == []


@CODES
def test_three_of_the_longest_cards_have_room_and_the_figures_give_way_first(made, code):
    cards = in_its_language([longest(k) for k in range(3)], code)
    assert all(LONGEST["title"] - 9 < len(card["title"]) <= LONGEST["title"] and LONGEST["line"] - 13 < len(card["quote"]) <= LONGEST["line"] for card in cards)
    drawn = made(code, cards, NAME[code])["painted"][0]
    large, small = sizes(drawn)
    assert 48 <= large <= 64 and 36 <= small <= 46 and figures(drawn) == [False, False]
    for card, (_, words) in zip(cards, cards_of(drawn), strict=True):
        assert " ".join(one["words"] for one in words) == f"{card['title']} {card['quote']}", "nothing of it is cut"
        assert len([one for one in words if one["size"] == large]) <= 2 and len([one for one in words if one["size"] == small]) <= 4
    assert has_room(drawn) == []


@CODES
def test_what_is_still_too_long_ends_after_a_whole_word_with_three_dots(made, code):
    long = {"en": "womanhood under the mammoth banyan tree ", "kn": "ವಟವೃಕ್ಷದ ಪ್ರದಕ್ಷಿಣೆಗಳನ್ನು ಹಾಕಬೇಕಾಗುತ್ತದೆ ಎಂದಳು "}[code]
    card = {"title": (long * 3).strip(), "quote": (long * 9).strip()}
    drawn = made(code, [card] * 3, NAME[code])["painted"][0]
    assert sizes(drawn) == [48, 36] and has_room(drawn) == []
    for _, words in cards_of(drawn):
        for size, most, whole in ((48, 2, card["title"]), (36, 4 if code == "en" else 3, card["quote"])):
            rows = [one["words"] for one in words if one["size"] == size]
            assert len(rows) == most and rows[-1].endswith("…") and not any("…" in row for row in rows[:-1])
            said = " ".join(rows).removesuffix("…")
            assert whole.startswith(said) and whole[len(said)] == " ", "after a whole word"


@CODES
def test_one_word_that_is_wider_than_a_card_is_cut_with_three_dots(made, code):
    word = {"en": "W" * 32, "kn": "ಪ್ರದಕ್ಷಿಣೆಗಳನ್ನುಹಾಕಬೇಕಾಗುತ್ತದೆಎಂದಳು" * 2}[code]
    drawn = made(code, [{"title": word, "quote": word}] * 3)["painted"][0]
    assert has_room(drawn) == []
    for _, words in cards_of(drawn):
        assert words[0]["words"].endswith("…") and word.startswith(words[0]["words"][:-1])


NAMES = {"en": ("Asha", "Venkatalakshmi Subrahmanyam", "Mammoth Womanhood Wwwwwwwwwwwwwwwwwwwwww"), "kn": ("ಆಶಾ", "ವೆಂಕಟಲಕ್ಷ್ಮಿ ಸುಬ್ರಹ್ಮಣ್ಯ", ("ಮಹಾಮಹಿಮ " * 5)[:40])}


@CODES
def test_her_name_stands_in_one_row_and_a_long_one_gets_the_place_of_the_woman_with_the_book(made, code):
    short, long, longer = NAMES[code]
    assert len(longer) == 40
    found = []
    for name in (short, long, longer):
        drawn = made(code, SHORT[code], name)["painted"][0]
        assert has_room(drawn) == []
        found.append((drawn["words"][-1], figures(drawn)))
    (one, with_her), (two, without), (three, too) = found
    assert (one["words"], one["size"], with_her) == (short, 56, [True, True])
    assert two["words"] == long and 36 <= two["size"] <= 56 and without == too == [True, False], "she goes, the boy stays"
    assert three["size"] == 36 and three["words"].endswith("…") and longer.startswith(three["words"][:-1].strip()) and len(three["words"]) > 20


@CODES
def test_without_a_name_none_stands_there(made, code):
    drawn = made(code, SHORT[code][:2])["painted"][0]
    assert [one["words"] for one in drawn["words"]][-2:] == WORDS[code]["app"] and "" not in [one["words"] for one in drawn["words"]]


def test_a_name_in_the_other_languages_letters_has_letters_of_its_own_too(made):
    drawn = made("en", SHORT["en"][:1], "ಆಶಾ")["painted"][0]
    assert re.search(r"Young Serif.*Noto Serif Kannada", drawn["words"][-1]["font"])


@CODES
def test_every_letter_that_stands_there_was_asked_for_in_its_own_font(made, code):
    """Google sends a font in pieces, each only for its own letters."""
    spy = """() => { window.asked = []; const real = document.fonts.load.bind(document.fonts);
      document.fonts.load = (font, words) => { window.asked.push([font, words ?? ""]); return real(font, words); }; }"""
    cards = in_its_language([longest(0)], code) + SHORT[code][:1]
    drawn = made(code, cards, "Asha ಆಶಾ", script=spy)["painted"][0]
    asked = {}
    for font, words in made.page.evaluate("window.asked"):
        weight, family = font.split(" ")[0], font.split("px ")[1]
        asked[family] = asked.get(family, set()) | set(words)
        assert weight == ("700" if family.startswith('"Noto') else "400")
    for one in drawn["words"]:
        assert set(one["words"]) <= asked.get(one["font"].split("px ")[1], set()), one["words"]
