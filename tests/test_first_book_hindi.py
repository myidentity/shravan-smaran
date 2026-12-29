"""The first book in Hindi: what the model is told for it alone, and its text, its cuts and its sound in both milestones."""

import json
import re
import unicodedata

import pytest

from book import prompts
from book.books import BOOKS
from book.checks import fault_in
from book.names import load_names, names_for
from book.night import lines_in, numbers_of, part_in, times_file
from book.speaks import lacks_pieces, load_speaks, speaks_file
from book.voices import load_voices

MARATHI = lines_in("mr") | lines_in("mr", night=2)


def told(language, book=BOOKS["shyamchi_aai"]):
    given = ([355], [], "355\tx")
    return [prompts.translate_task(language, *given, True, 2, book), prompts.second_read_task(language, *given[1:], False, 2, book)]


def test_who_says_tu_and_of_whom_respect_is_told_for_hindi_alone():
    """Hindi must choose where Marathi and English need not: left to itself the model had his mother say तू and तुम to him by turns, and him speak of her in two ways."""
    hint = prompts.TOLD["shyamchi_aai"].in_language["hi"]
    assert all(hint in task for task in told("hi")) and not any(hint in task for code in ("en", "kn", "te") for task in told(code))
    assert not any(hint in task for task in told("hi", BOOKS["hungry_stones"]))


def fault(number, line):
    return fault_in(number, line, "hi", MARATHI, names_for("hi"))


def test_hindi_has_one_word_for_what_stands_in_many_lines():
    """In Hindi पड़ाव, which is the Marathi's word for the rowing boat, is what the app calls a milestone."""
    assert "नाव" in fault(435, "पड़ाव में भी भीड़ थी।") and fault(435, "नाव में भी भीड़ थी।") is None
    assert "जहाज़" in fault(427, "नाव दूर दिखने लगी थी।") and fault(427, "जहाज़ दूर दिखने लगा था।") is None
    assert "बुआ" in fault(454, "माँ ने प्यार से मौसी के बच्चे को लिया।") and fault(454, "माँ ने प्यार से बुआ के बच्चे को लिया।") is None
    assert "ननद" in fault(456, "माँ पहले दीदी के बच्चे को चुप कराती थीं।") and "दीदी" in fault(452, "माँ ने बुआ से कहा, 'ननद, उसे मुझे दो।'")
    assert "परिक्रमा" in fault(280 + 1, "मैं तीन प्रदक्षिणा लगाऊँगी।") and "बरगद" in fault(298, "मैं वट के पेड़ पर नहीं जाऊँगा।")
    assert fault(407, "किसी का जी मिचलाता है।") is None, "in line 407 the same letters mean that somebody is seasick"
    assert not {"बुआ", "नाव", "जहाज़", "दीदी"} & {name.spelled["hi"] for name in load_names()}, "everyday words are no names"


PARTS = [(1, 2), (2, 1)]  # (night, part), as the app reads them
LASTS = {1: 355, 2: 542}  # seconds: 5 minutes 55, and 9 minutes 2
FIRST = BOOKS["shyamchi_aai"]


@pytest.mark.parametrize(("night", "part"), PARTS)
def test_every_line_passes_the_checks_of_the_book_and_holds_no_number_or_letter_that_is_not_its_own(night, part):
    lines = part_in("hi", part, night=night)
    assert {number: said for number, line in lines.items() if (said := fault(number, line))} == {}
    assert [number for number, line in lines.items() if unicodedata.normalize("NFC", line) != line] == [], "ड़ and ज़ are written in one way, or a search for a word finds half of it"
    assert [number for number, line in lines.items() if re.search(r"[A-Za-z\tळऱॲ]", line) or str(number) in line] == []


@pytest.mark.parametrize(("night", "part"), PARTS)
def test_every_line_that_is_cut_has_its_hindi_pieces(night, part):
    """Without them the storyteller would say what the mother and the boy say."""
    texts = {code: lines_in(code, night=night) for code in ("en", "kn", "hi")}
    speaks = load_speaks(speaks_file(part, FIRST.folder, night), numbers_of(part, night), load_voices(FIRST), texts)
    assert [lacks_pieces(speaks, code) for code in texts] == [[], [], []]
    who = {number: {code: {who for who, _ in pieces} for code, pieces in row.items()} for number, row in speaks.items() if not isinstance(row, str)}
    assert who and all(by["hi"] == by["en"] == by["kn"] for by in who.values())


@pytest.mark.parametrize(("night", "part"), PARTS)
def test_every_line_has_its_second_in_the_sound_and_none_lies_beyond_its_end(night, part):
    times = json.loads(times_file("hi", part, night=night).read_text(encoding="utf-8"))
    starts = [*times["starts"].values(), times["seconds"]]
    assert list(times["starts"]) == [str(number) for number in part_in("hi", part, night=night)] and starts[0] == 0
    assert all(end - start > 0.5 for start, end in zip(starts, starts[1:])) and int(times["seconds"]) == LASTS[night]


def test_the_second_milestone_has_its_name_in_hindi():
    called = json.loads((FIRST.folder / "night-02.called.json").read_text(encoding="utf-8"))
    assert list(called) == ["en", "kn", "hi"] and called["hi"] in lines_in("hi", night=2)[381]


def test_no_line_calls_a_child_what_a_lover_is_called_or_the_port_a_monkey():
    """What the model had written, and a Hindi reader would laugh at: प्यारे, प्रिय, and बंदर for the Marathi harbour."""
    said = " ".join(line for night, part in PARTS for line in part_in("hi", part, night=night).values())
    assert not re.search(r"(?<!\S)(प्यारे[।?!]|प्रिय[।?!]|बंदर(?!गाह))", said)
