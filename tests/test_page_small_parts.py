"""The small parts that every page shares, by themselves: a moment of the sound and its line, the phone's language, what is typed, the call's library, the
colours."""

import re

import pytest

from tests.page_server import PAGE
from tests.page_together_browser import browser, club, phone  # noqa: F401

pytestmark = pytest.mark.browser


@pytest.fixture
def part(phone):
    """part("night.js", "(m) => ...") runs something with one module of the page."""
    page = phone()
    return lambda module, what: page.evaluate(f"import('/page/js/{module}').then({what})")


def test_the_line_at_a_moment_and_the_minutes_of_the_whole(part):
    night = "new m.Night({first: 4, last: 6, seconds: 130, sound: '', lines: {}, starts: {4: 0, 5: 9.5, 6: 70}})"
    assert part("night.js", f"(m) => {{ const night = {night}; return [0, 9.4, 9.5, 69, 70, 500].map(night.lineAt.bind(night)); }}") == [4, 4, 5, 5, 6, 6]
    assert part("night.js", f"(m) => {night}.minutes()") == 2


def test_the_language_of_a_phone_that_has_no_words_here_is_english(part):
    assert part("languages.js", "(m) => ['kn-IN', 'fr', undefined].map((tag) => m.phoneLanguage(['en', 'kn'], tag))") == ["kn", "en", "en"]


def test_what_is_typed_can_never_become_markup(part):
    typed = "(m) => { const place = document.createElement('div'); m.put(place, m.html`<p>${'<img src=x>'}</p>`); return place.innerHTML; }"
    assert part("html.js", typed) == "<p>&lt;img src=x&gt;</p>"


def test_the_library_is_one_fixed_version_with_its_hash():
    module = (PAGE / "js" / "livekit.js").read_text(encoding="utf-8")
    assert re.search(r'"https://cdn\.jsdelivr\.net/npm/livekit-client@\d+\.\d+\.\d+/', module)
    assert re.search(r'"sha384-[A-Za-z0-9+/=]{64}"', module)


COLOURS = "bench.css", "older.css"  # the second once more, for older browsers
DRAWINGS = ("alone/parts.js", "cards/drawings.js", "together/figures.js", "together/faces.js", "open_evening/puppets.js", "kept/drawings.js", "kept/picture.js", "shelf/covers.js", "shelf/covers_india.js", "shelf/covers_england.js")


def test_the_picture_that_is_sent_has_the_colours_of_the_light_look():
    """A canvas does not know the page's style, so they are written once more there."""
    all_of_them = re.findall(r"--([\w-]+): (?:light-dark\()?(#[0-9a-f]{6})\b", (PAGE / "css/bench.css").read_text(encoding="utf-8"))
    named = dict(reversed(all_of_them))  # the first word on each: some screens change one for themselves
    held = re.search(r"export const LIGHT = \{(.+?)\};", (PAGE / "js/kept/drawings.js").read_text(encoding="utf-8"), re.DOTALL)[1]
    there = {name.strip('"'): colour for name, colour in re.findall(r'("?[\w-]+"?): "(#[0-9a-f]{6})"', held)}
    assert len(there) > 20 and {name: colour for name, colour in there.items() if named.get(name, colour) != colour} == {}
    assert set(there) - set(named) == set()


def test_colours_are_named_in_one_place_only():
    for sheet in (PAGE / "css").glob("*.css"):
        if sheet.name not in COLOURS:
            assert not re.search(r"#[0-9a-fA-F]{3,8}\b", sheet.read_text(encoding="utf-8")), sheet.name
    for script in (PAGE / "js").rglob("*.js"):
        if not script.as_posix().endswith(DRAWINGS):
            assert not re.search(r"#[0-9a-fA-F]{6}\b", script.read_text(encoding="utf-8")), script.name
