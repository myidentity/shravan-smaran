"""Every word that the page of somebody who reads alone asks for is there, in both languages; and an older browser has every colour."""

import re
from functools import reduce

from tests.page_server import PAGE
from tests.phone import words_in


def test_every_word_the_page_asks_for_is_there_in_both_languages():
    asked = set()
    for file in (PAGE / "js" / "alone").rglob("*.js"):
        text = file.read_text(encoding="utf-8")
        asked |= set(re.findall(r'(?:say|means|whole)\((?:say, )?"([\w.]+)"', text))
        asked |= set(re.findall(r'"((?:over|one|come|did|no|read|type|ask|not|searching)_[\w]+)"', text)) - {"read_far", "not_you", "not_begun", "read_on"}  # two presses, how far she is in a night, and a word of the letters
    assert len(asked) > 40
    for language in ("en", "kn"):
        words = words_in(language)["alone"]
        missing = {key for key in asked if reduce(lambda part, name: part.get(name) if isinstance(part, dict) else None, key.split("."), words) is None}
        assert missing == set(), language


def test_a_browser_without_light_dark_gets_every_colour_of_both_looks():
    style, older = ((PAGE / "css" / name).read_text(encoding="utf-8") for name in ("bench.css", "older.css"))
    colours = re.findall(r"^\s*(--[\w-]+): light-dark\(([^,]+), ([^)]+)\);", style, re.M)
    assert len(colours) > 25
    for name, light, dark in colours:
        assert re.findall(rf"^\s*{name}: ([^;]+);", older, re.M) == [light, dark], name
