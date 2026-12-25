"""The book's own sentence under a card: chosen by the check, among the part's lines that have room on a card, and copied by its number."""

import pytest

from tests.made_night import FIRST, LAST, LINES
from tests.smaran_stand_ins import CardModels, cards, english
from tests.worker_stand_ins import purse_in
from worker.smaran.given import for_the_part
from worker.smaran.sentence import its_sentence
from worker.smaran.written import read_cards

QUESTION, QUOTE = "What did Shyam do at one?", LINES["mr"][5]


@pytest.fixture
def sentence(tmp_path, made_night):
    """The number of the line under one card, which says that it rests on this one."""

    async def _sentence(line=5, words=QUOTE, rests=None):
        given, _sentence.notes = for_the_part(made_night), []
        _sentence.models = CardModels(rests={QUESTION: rests or {}})
        whole = cards(english(quote={"line": line, "words": words}), *(english(n) for n in range(1, 6)))
        [card, *_] = read_cards(whole.choices[0].message.content, given)
        return await its_sentence(card, given, made_night, _sentence.models, purse_in(tmp_path), _sentence.notes.append)

    return _sentence


async def test_the_check_chooses_it_for_the_points_that_were_proved(sentence):
    assert await sentence(rests={9: 0.8}) == 9
    [asked] = sentence.models.asked_to_check
    line = asked["questions"]["line"]
    told = "Shyam hid key 1 at one. Shyam hid key 2 at one."
    assert line["instructions"] == f'A reader asked: "{QUESTION}" and is told: "{told}" Which one line tells this most plainly?'
    assert set(line["criteria"]) == {f"{n:03}" for n in range(FIRST, LAST + 1)} | {"none"}, "no line from outside the part is offered"
    assert LINES["en"][LAST] in asked["state"] and LINES["en"][1] not in asked["state"]


@pytest.mark.parametrize("sure, line", [(0.7, 9), (0.69, 5), (0.0, 5)])
async def test_where_it_is_not_sure_the_cards_own_quote_stays(sentence, sure, line):
    assert await sentence(rests={9: sure}) == line and sentence.notes == []


@pytest.mark.parametrize("words", [QUOTE, f"“{QUOTE}”", f"'{QUOTE[:-1]}", "मराठी", f' "{QUOTE}'])
async def test_a_quote_stands_word_for_word_but_for_the_marks_at_its_ends(sentence, words):
    assert await sentence(words=words) == 5


@pytest.mark.parametrize(
    "line, words",
    [
        (5, "ओळ 5 मराठि."),  # one letter changed
        (5, "ओळ 5 मराठ"),  # its last sign is missing
        (5, "ओळ मराठी"),  # not an unbroken piece
        (5, LINES["mr"][6]),  # it stands in another line
        (3, LINES["mr"][3]),  # before the part's first line
        (99, QUOTE),
        (5, "“”"),
        (5, " "),
    ],
)
async def test_a_quote_that_does_not_stand_in_a_line_of_the_part_is_none(sentence, line, words):
    assert await sentence(line=line, words=words) is None
    assert sentence.notes == [f"no line is found under it, and its quote does not stand in line {line}"]
    assert await sentence(line=line, words=words, rests={9: 0.9}) == 9, "but the check may find one"


@pytest.mark.parametrize("language", ["en", "kn"])
async def test_a_line_that_is_longer_than_90_letters_in_some_language_is_not_offered(sentence, made_night, monkeypatch, language):
    monkeypatch.setitem(made_night.lines(language), 9, "a" * 90)
    assert await sentence(rests={9: 0.9}) == 9
    monkeypatch.setitem(made_night.lines(language), 9, "a" * 91)
    assert await sentence(rests={9: 0.9}) == 5
    assert "009" not in sentence.models.asked_to_check[0]["questions"]["line"]["criteria"]
    monkeypatch.setitem(made_night.lines(language), 5, "a" * 91)
    assert await sentence() is None and sentence.notes == ["no line is found under it, and line 5 is too long for its place"]
