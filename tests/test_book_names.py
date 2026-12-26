"""The names of the book in the lines of both nights: one spelling for each, and none that is an everyday word where somebody looks for names."""

import hashlib
import json

import pytest

from book.checks import fault_in
from book.languages import LANGUAGES
from book.names import JOINERS, NAMES_FILE, found_in, lines_of, load_names, names_for, spelling_pattern
from book.night import NIGHTS, lines_in

NAMES = load_names()
OF_NIGHT_ONE = 34
NEW = {  # and the lines of Night Two in which each stands
    "Harnai": [366, 368, 372, 374, 375, 376, 378, 381],
    "Ratnagiri": [359, 360],
    "Suvarnadurg": [374],
    "Chandrasen": [377],
    "Namdev": [398],
    "Dnyanoba": [391],
    "Tukaram": [391],
    "Varkari": [388],
}


def test_the_names_of_night_one_are_spelled_as_they_were_to_the_letter():
    rows = json.loads(NAMES_FILE.read_text(encoding="utf-8"))[:OF_NIGHT_ONE]
    assert hashlib.sha256(json.dumps(rows, ensure_ascii=False).encode("utf-8")).hexdigest() == (
        "5f4d45d62ebb06a1b12e48043e7b29a31c47810b5d73a2cd0b6b86a4abd2f72b"
    )


def test_night_two_brings_eight_names_and_each_stands_in_its_lines():
    marathi = lines_in("mr", night=2)
    assert {name.spelled["en"]: lines_of(name, marathi, NAMES) for name in NAMES[OF_NIGHT_ONE:]} == NEW and len(NEW) == 8
    assert all(set(name.spelled) == set(LANGUAGES) for name in NAMES)


def test_no_new_name_stands_in_a_line_of_night_one():
    marathi = lines_in("mr")
    assert [name.spelled["en"] for name in NAMES[OF_NIGHT_ONE:] if lines_of(name, marathi, NAMES)] == []


@pytest.mark.parametrize("night", NIGHTS)
@pytest.mark.parametrize("language", ["en", "kn"])
def test_a_new_name_is_seen_in_a_line_only_where_the_marathi_has_it(language, night):
    """Answers and letters are searched for all names: one that were also the beginning of an everyday word would be seen where nobody named it."""
    marathi = lines_in("mr", night=night)
    seen = [
        (name.spelled["en"], number)
        for number, line in lines_in(language, night=night).items()
        for name in NAMES[OF_NIGHT_ONE:]
        if spelling_pattern(name, language).search(JOINERS.sub("", line)) and name not in found_in(number, marathi[number], NAMES)
    ]
    assert seen == []


def test_the_port_is_no_harness_and_the_sister_no_name():
    english = [spelling_pattern(name, "en") for name in NAMES[OF_NIGHT_ONE:]]
    assert not any(name.search("Krishna holds the harness of the horses at the harbour.") for name in english)
    assert not any("अक्का" in name.spelled["mr"] for name in NAMES), "in Kannada every elder sister is called so"


@pytest.mark.parametrize("night", NIGHTS)
@pytest.mark.parametrize("language", [code for code in LANGUAGES if code != "mr"])
def test_every_line_that_is_made_passes_every_check(language, night):
    marathi, lines = lines_in("mr", night=night), lines_in(language, night=night)
    assert {number: fault for number, line in lines.items() if (fault := fault_in(number, line, language, marathi, names_for(language)))} == {}
