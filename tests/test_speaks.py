"""Who speaks each line of a part: the table held against the text, and against the voices."""

import json

import pytest

from book import record
from book.books import BOOKS, FIRST
from book.night import part_in, write_json
from book.sarvam import Plain
from book.say import VOICE
from book.speaks import load_speaks, read_by, speaks_file
from book.voices import TELLER, load_voices
from tests.made_book import KEY, lay
from tests.stand_in import never_called
from worker.open_evening.voices import VOICES as EVENING

PARTS = {1: 2, 2: 1}  # {night: the part that the app reads}
OWED = ("en", "kn", "hi")  # the languages in which each who speaks has a voice
OF_THE_STONES = ("en", "kn")
VOICES = {TELLER: VOICE, "mother": "a_low_voice", "boy": "a_high_voice"}
LINES = {
    "en": {10001: "Ratan went to Kolkata.", 10002: 'She called, "Ratan!" and he came.', 10003: "Go.", 10004: "I go."},
    "kn": {10001: "ರತನ್ ಹೋದನು.", 10002: "'ರತನ್!' ಎಂದು ಕರೆದಳು.", 10003: "ಹೋಗು.", 10004: "ಹೋಗುವೆ."},
}
CUT = {
    "en": [["teller", "She called,"], ["mother", '"Ratan!"'], ["teller", "and he came."]],
    "kn": [["mother", "'ರತನ್!'"], ["teller", "ಎಂದು ಕರೆದಳು."]],
}
TABLE = {"10002": CUT, "10003": "mother", "10004": "boy"}


def of(table, language="en", tmp_path=None):
    write_json(tmp_path / "speaks.json", table)
    return read_by(load_speaks(tmp_path / "speaks.json", LINES["en"], VOICES, LINES), language, LINES[language], VOICES)


def test_each_line_is_read_by_who_speaks_it_and_a_cut_one_in_its_pieces(tmp_path):
    assert of(TABLE, "en", tmp_path) == {
        10001: [(VOICE, "Ratan went to Kolkata.")],
        10002: [(VOICE, "She called,"), ("a_low_voice", '"Ratan!"'), (VOICE, "and he came.")],
        10003: [("a_low_voice", "Go.")],
        10004: [("a_high_voice", "I go.")],
    }
    assert of(TABLE, "kn", tmp_path)[10002] == [("a_low_voice", "'ರತನ್!'"), (VOICE, "ಎಂದು ಕರೆದಳು.")]


def test_a_cut_line_is_read_whole_by_the_storyteller_where_the_table_has_no_pieces(tmp_path):
    only_english = TABLE | {"10002": {"en": CUT["en"]}}
    assert of(only_english, "kn", tmp_path)[10002] == [(VOICE, LINES["kn"][10002])] and of(only_english, "kn", tmp_path)[10003] == [("a_low_voice", "ಹೋಗು.")]


@pytest.mark.parametrize(
    ("row", "why"),
    [
        ({"10005": "mother"}, "line 10005 is not in this part"),
        ({"10004": "uncle"}, "uncle, who has no voice"),
        ({"10002": CUT | {"en": [["uncle", 'She called, "Ratan!" and he came.']]}}, "uncle, who has no voice"),
        ({"10002": CUT | {"en": CUT["en"][:2]}}, "line 10002 in en"),  # the last piece is missing
        ({"10002": CUT | {"en": [["teller", "She called,"], ["mother", '"Ratan"'], ["teller", "and he came."]]}}, "line 10002 in en"),  # one mark is
        ({"10002": CUT | {"kn": CUT["kn"][::-1]}}, "line 10002 in kn"),  # the right words in another order, in a language that is not the one being recorded
        ({"10002": CUT | {"en": [["teller", 'She called, "Ratan!"'], ["mother", ""], ["teller", "and he came."]]}}, "line 10002 in en"),
        ({"10002": CUT | {"hi": [["teller", "उसने"], ["mother", "बुलाया।"]]}}, "line 10002 in hi"),  # a language in which there is no such line
    ],
)
def test_a_table_that_does_not_hold_against_the_text_is_refused(tmp_path, row, why):
    with pytest.raises(Plain, match=why):
        of(TABLE | row, "en", tmp_path)


def test_the_recording_command_looks_at_the_table_before_anything_else(tmp_path, monkeypatch, capsys):
    book = lay(monkeypatch, tmp_path, "lines", "texts")
    write_json(book.folder / "voices.json", {"teller": {"voice": VOICE, "why": "."}, "mother": {"voice": "a_low_voice", "why": "."}})
    command = ["--book", KEY, "--lang", "en", "--part", "1", "--yes"]
    for wrong in ({"10009": "mother"}, {"10002": "uncle"}, {"10002": {"kn": [["mother", "ಇದು"], ["teller", "ಸಾಲು."]]}}):
        write_json(speaks_file(1, book.folder), wrong)
        assert record.main(command, env={}, make_client=never_called, data=tmp_path) == 1
        assert "speaks.json" in capsys.readouterr().err


def test_a_part_without_a_table_is_read_by_the_storyteller_alone(tmp_path):
    speaks = load_speaks(tmp_path / "speaks.json", LINES["en"], VOICES, LINES)
    assert read_by(speaks, "en", LINES["en"], VOICES) == {number: [(VOICE, line)] for number, line in LINES["en"].items()}


# The tables of the first book, as they lie there


def table(night):
    return json.loads(speaks_file(PARTS[night], FIRST.folder, night).read_text(encoding="utf-8"))


@pytest.mark.parametrize("night", PARTS)
def test_the_books_own_table_holds_against_every_language_and_cuts_a_line_in_each_that_is_owed(night):
    texts = {language: part_in(language, PARTS[night], night=night) for language in OWED}
    speaks = load_speaks(speaks_file(PARTS[night], FIRST.folder, night), texts["en"], load_voices(FIRST), texts)
    assert speaks and all(set(row) == set(OWED) for row in table(night).values() if not isinstance(row, str))


def whose(night, key):
    """The lines that somebody speaks, whole or in a piece."""
    rows = table(night).items()
    return {int(number) for number, row in rows if row == key or not isinstance(row, str) and any(who == key for pieces in row.values() for who, _ in pieces)}


def test_who_speaks_in_night_one():
    mother = {260, *range(264, 268), 270, 271, *range(275, 282), *range(287, 296), *range(305, 326), 347, 348, 349}
    boy = {261, 262, 263, 272, 273, 284, 285, *range(297, 303), *range(335, 346)}
    assert (whose(1, "mother"), whose(1, "shyam")) == (mother, boy) and len(mother) == 47 and len(boy) == 24
    assert not {274, 296, 328, 354} & {int(number) for number in table(1)}, "who said it, and her words as he remembers them, are the storyteller's"


def test_who_speaks_in_night_two():
    assert whose(2, "mother") == {452, 453, 460, 461, 462, 463} and whose(2, "aunt") == {430, 431} and whose(2, "rowers") == {413}
    assert [whose(2, key) for key in ("ram", "villager", "boy", "namdev")] == [{355}, {386}, {395}, {397}]
    assert not whose(2, "shyam") and not {357, 392, 393, 394} & {int(number) for number in table(2)}, "the grown Shyam is the storyteller"


@pytest.mark.parametrize("night", PARTS)
def test_a_cut_line_says_who_said_it_in_the_storytellers_voice(night):
    """Every piece of the storyteller's in a cut line holds no quotation mark, and every piece of somebody else's holds one: none is given to the wrong of the two."""
    marks = ('"', "'")
    for row in table(night).values():
        for who, words in [piece for pieces in ({} if isinstance(row, str) else row).values() for piece in pieces]:
            assert (words[0] in marks) == (who != TELLER), words


@pytest.mark.parametrize("night", PARTS)
def test_a_cut_line_is_said_by_the_same_people_in_every_language(night):
    for number, row in table(night).items():
        if not isinstance(row, str):
            assert len({frozenset(who for who, _ in pieces) for pieces in row.values()}) == 1 and all(len(pieces) > 1 for pieces in row.values()), number


# That of the second book, in whose first part two people say "I"


def test_the_stranger_tells_his_own_story_and_everything_before_it_is_the_travellers():
    stones = BOOKS["hungry_stones"]
    texts = {language: part_in(language, 1, book=stones) for language in OF_THE_STONES}
    speaks = load_speaks(speaks_file(1, stones.folder), texts["en"], load_voices(stones), texts)
    assert speaks == dict.fromkeys(range(10020, 10053), "stranger") and max(texts["en"]) == 10052
    assert texts["en"][10019] == "That night I did not sleep anymore." and texts["en"][10020].startswith("Because of a difference of opinion"), "the one ends and the other begins"


def test_no_voice_of_a_character_is_heard_in_two_books_or_at_the_open_evening():
    """Whoever goes from one book into the other would take the stranger for somebody of Shyam's village."""
    of_characters = [set(load_voices(book).values()) - {VOICE} for book in BOOKS.values()]
    everybody = set.union(*of_characters)
    assert len(of_characters) == 3 and sum(map(len, of_characters)) == len(everybody) and everybody.isdisjoint(EVENING.values())
