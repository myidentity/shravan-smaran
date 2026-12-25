"""The page's small parts by themselves: cutting a line, finding a line in the sound, the minutes, the ruler, the words."""

import json
import re

import pytest

from tests.page_browser import browser, club, phone  # noqa: F401
from tests.page_server import PAGE

pytestmark = pytest.mark.browser


@pytest.fixture
def part(phone):
    """part("pieces.js", "(m) => ...") runs something with one module of the page."""
    page = phone()
    return lambda module, what: page.evaluate(f"import('/page/js/{module}').then({what})")


def test_a_line_is_cut_at_a_comma_or_else_at_a_space(part):
    cut = "(m) => m.cut('one two, three four five six', (piece) => piece.length <= %d)"
    assert part("pieces.js", cut % 60) == ["one two, three four five six"]
    assert part("pieces.js", cut % 15) == ["one two,", "three four five", "six"]
    assert part("pieces.js", cut % 1) == ["one", "two,", "three", "four", "five", "six"]


def test_each_piece_is_shown_for_its_share_of_the_letters(part):
    at = "(m) => [0, 0.79, 0.81, 1].map((share) => m.pieceAt(['12345678', '90'], share))"
    assert part("pieces.js", at) == [0, 0, 1, 1]


def test_the_line_at_a_moment_and_the_minutes_that_are_left(part):
    night = "new m.Night({first: 4, last: 6, seconds: 130, sound: '', lines: {}, starts: {4: 0, 5: 9.5, 6: 70}})"
    lines = f"(m) => [0, 9.4, 9.5, 69, 70, 500].map({night}.lineAt)"
    assert part("night.js", lines.replace("lineAt)", "lineAt.bind(night))").replace("(m) =>", f"(m) => {{ const night = {night}; return") + "; }") == [4, 4, 5, 5, 6, 6]
    assert part("night.js", f"(m) => [4, 5, 6].map({night}.minutesFrom)") == [3, 3, 1]
    assert part("night.js", f"(m) => {night}.minutes()") == 2


def test_the_phones_own_languages_stand_first(part):
    order = "(m) => m.inPhoneOrder(['en', 'kn', 'te'], ['te-IN', 'hi', 'KN'])"
    assert part("languages.js", order) == ["te", "kn", "en"]
    assert part("languages.js", "(m) => ['kn-IN', 'fr', undefined].map((tag) => m.phoneLanguage(['en', 'kn'], tag))") == ["kn", "en", "en"]


def test_what_is_typed_can_never_become_markup(part):
    typed = "(m) => { const place = document.createElement('div'); m.put(place, m.html`<p>${'<img src=x>'}</p>`); return place.innerHTML; }"
    assert part("html.js", typed) == "<p>&lt;img src=x&gt;</p>"


def test_the_two_languages_have_the_same_words():
    english, kannada = (json.loads((PAGE / "words" / f"{code}.json").read_text(encoding="utf-8")) for code in ("en", "kn"))
    assert english.keys() == kannada.keys()
    assert english["label"].keys() == kannada["label"].keys()
    values = [kannada[key] for key in kannada if isinstance(kannada[key], str) and key not in ("code",)]
    for text in [*values, *kannada["label"].values(), *kannada["book"]]:
        assert not re.search("[A-Za-z]", re.sub(r"\{\w+\}", "", text)), text


def test_the_library_is_one_fixed_version_with_its_hash():
    module = (PAGE / "js" / "livekit.js").read_text(encoding="utf-8")
    assert re.search(r'"https://cdn\.jsdelivr\.net/npm/livekit-client@\d+\.\d+\.\d+/', module)
    assert re.search(r'"sha384-[A-Za-z0-9+/=]{64}"', module)


COLOURS = "look.css", "bench.css", "older.css"  # of a club's page; of the page for one person, and once more for older browsers
DRAWINGS = ("alone/parts.js", "together/figures.js", "together/faces.js")


def test_colours_are_named_in_one_place_only():
    for sheet in (PAGE / "css").glob("*.css"):
        if sheet.name not in COLOURS:
            assert not re.search(r"#[0-9a-fA-F]{3,8}\b", sheet.read_text(encoding="utf-8")), sheet.name
    for script in (PAGE / "js").rglob("*.js"):
        if script.as_posix().endswith(DRAWINGS):
            continue
        assert not re.search(r"#[0-9a-fA-F]{6}\b", script.read_text(encoding="utf-8")), script.name
