"""Only what is proved goes into the other languages, text by text; what fails in one of them goes in every one."""

import inspect
import json
import re
from dataclasses import replace

import pytest

from book.night import lines_in
from book.reading import WORDS
from book.sarvam import NotBilled
from tests.smaran_stand_ins import CardModels, cards, english
from tests.stand_in import refused
from tests.worker_stand_ins import purse_in
from worker.into_language import asked_to_put, put_into
from worker.smaran.given import for_the_part
from worker.smaran.languages import in_every_language
from worker.smaran.written import read_cards
from worker.told import sentences

# What every other caller of `put_into` has sent since answers in writing are put into Kannada, letter for letter.
AS_EVER = """\
You translate from English into Kannada. You get an answer about a story; give the same in Kannada, in plain words as
people speak at home. Use Kannada words, never an English word written in Kannada letters. Translate the meaning of
every sentence: who does what to whom stays the same. Give the translation and nothing else, no heading and no name before
it.
These are written so: Shyam = ಶ್ಯಾಮ್.
"""


def test_who_puts_an_answer_into_kannada_sends_the_same_letters_as_before():
    given = {"words": [], "examples": [("A lamp.", "ದೀಪ.")]}
    system, one, same, asked = asked_to_put("Shyam hid it.", "kn", given)
    assert system == {"role": "system", "content": AS_EVER}
    assert (one["content"], same["content"], asked) == ("A lamp.", "ದೀಪ.", {"role": "user", "content": "Shyam hid it."})
    assert [name for name, one in inspect.signature(put_into).parameters.items() if one.default is inspect.Parameter.empty] == [
        "english", "language", "given", "state", "write", "check",
    ]  # fmt: skip


@pytest.fixture
def put(tmp_path, made_night):
    """Puts one card, proved in English, into the other languages. Gives it, or None."""
    given = replace(for_the_part(made_night), count=1)

    async def _put(card=None, **answers):
        _put.models, _put.notes = CardModels(**answers), []
        [card] = read_cards(cards(card or english(many=3)).choices[0].message.content, given)
        return await in_every_language(card, given, made_night, _put.models, purse_in(tmp_path), _put.notes.append)

    return _put


QUESTION, TITLE, ONE, TWO, THREE = "What did Shyam do at one?", "Shyam at one", *(f"Shyam hid key {n} at one." for n in (1, 2, 3))


async def test_each_text_goes_alone_with_the_books_words_and_is_held_against_the_english(put, made_night):
    card = await put()
    assert (card.question, card.title) == ({"en": QUESTION, "kn": "ಶ್ಯಾಮ ಏನು ಮಾಡಿದ ಅ?"}, {"en": TITLE, "kn": "ಶ್ಯಾಮ ಅ"})
    assert [point["kn"] for point in card.points] == ["ಶ್ಯಾಮ ಬಚ್ಚಿಟ್ಟ 1 ಅ.", "ಶ್ಯಾಮ ಬಚ್ಚಿಟ್ಟ 2 ಅ.", "ಶ್ಯಾಮ ಬಚ್ಚಿಟ್ಟ 3 ಅ."]
    asked = [request["messages"] for request in put.models.asked_to_put]
    assert [messages[-1]["content"] for messages in asked] == [QUESTION, TITLE, ONE, TWO, THREE]
    examples = sentences(made_night, "kn")["from_english"]["examples"]
    assert all([messages[1]["content"], messages[2]["content"]] == list(examples[0]) for messages in asked)
    assert all("Shyam = ಶ್ಯಾಮ್" in messages[0]["content"] for messages in asked)
    first, *others = put.models.questions
    assert first == f'Two questions about the story: "{QUESTION}" and "ಶ್ಯಾಮ ಏನು ಮಾಡಿದ ಅ?" Do both ask exactly the same, about the same person?'
    assert len(others) == 4 and all("Do both say the same" in text for text in others)
    assert put.notes == []


async def test_a_question_and_a_title_are_called_so_and_a_point_goes_as_an_answer_does(put):
    await put()
    said = [request["messages"][0]["content"] for request in put.models.asked_to_put]
    assert "You get a question about a story; do not answer it" in said[0]
    assert "You get the title of a small card about a story" in said[1] and all(text == AS_EVER for text in said[2:])
    assert "{" not in "".join(said)


async def test_the_rounds_of_the_tree_and_shame_go_in_the_books_own_words_on_a_card(put, made_night):
    """A model wrote "roaming" and "girth" for them, and "humiliation" for shame."""
    said, theirs = "Shyam made the rounds.", "ಶ್ಯಾಮ ಪ್ರದಕ್ಷಿಣೆ ಹಾಕಿದ."
    points = [{"en": said}, {"en": TWO}]
    card = await put(english(points=points), puts={said: ["ಶ್ಯಾಮ ಸುತ್ತಾಟ ಮಾಡಿದ.", theirs]})
    assert card.points[0] == {"en": said, "kn": theirs}
    assert "rounds = ಪ್ರದಕ್ಷಿಣೆ" in put.models.asked_to_put[2]["messages"][0]["content"]
    shame = {"en": "Shame for sin only", "kn": "ಪಾಪಕ್ಕೆ ಮಾತ್ರ ನಾಚಿಕೆ"}
    card = await put(english(title={"en": shame["en"]}), puts={shame["en"]: ["ಪಾಪಕ್ಕೆ ಮಾತ್ರ ಅವಮಾನ", shame["kn"]]})
    assert card.title == shame, "the first says humiliation"
    assert "rounds" not in [row[0] for row in sentences(made_night, "kn")["from_english"]["words"]], "answers in writing go as before"


@pytest.mark.parametrize("text, name", [(f'the story: "{QUESTION}"', "question"), (f'In English: "{TITLE}"', "title")])
async def test_a_question_or_a_title_that_fails_takes_its_card_along(put, text, name):
    assert await put(doubts={text: 0.2}) is None
    assert put.notes == [f"its {name} did not come right into Kannada"]


async def test_a_point_that_fails_goes_in_every_language_and_the_rest_is_asked_about_again(put):
    card = await put(doubts={f'In English: "{TWO}"': 0.2})
    assert [point["en"] for point in card.points] == [ONE, THREE] and all(len(point) == 2 for point in card.points)
    assert put.models.questions[-1] == f'A card asks: "{QUESTION}" and says: "{ONE} {THREE}" Does that answer the question?'
    assert put.notes == [f"left out, it did not come right into Kannada: {TWO}"]
    assert await put(doubts={f'In English: "{TWO}"': 0.2, "Does that answer": 0.3}) is None
    assert await put(doubts={'In English: "Shyam hid key': 0.2}) is None and put.notes[-1] == "no point is left"


async def test_who_she_is_must_stand_right_before_here_too(put):
    points = [{"en": ONE}, {"en": "She laughed."}, {"en": THREE}]
    card = await put(english(points=points), puts={"She laughed.": "ಅವಳು ನಕ್ಕಳು."}, doubts={f'In English: "{ONE}"': 0.2})
    assert [point["en"] for point in card.points] == [THREE]
    assert put.notes[-1] == "left out, without the one before it nobody knows who it is about: She laughed."


async def test_what_did_not_come_twice_has_failed_and_what_is_refused_ends_the_making(put):
    broken = [refused(500), refused(500)]
    card = await put(puts={TWO: broken})
    assert [point["en"] for point in card.points] == [ONE, THREE]
    assert await put(puts={TITLE: [refused(500), refused(500)]}) is None
    with pytest.raises(NotBilled):
        await put(puts={TWO: refused(401)})


async def test_a_title_has_no_full_stop_in_any_language(put):
    card = await put(english(title={"en": "Shyam at one."}), puts={TITLE: "ಶ್ಯಾಮ ಅ."})
    assert card.title == {"en": TITLE, "kn": "ಶ್ಯಾಮ ಅ"}


def test_the_words_of_night_two_go_as_its_own_kannada_has_them():
    """A model made a younger sister of the sister-in-law, a meal of the milk, and "steamer" in Kannada letters of the ship. Night One says none of these but "fed"."""
    english, kannada = lines_in("en", night=2), lines_in("kn", night=2)
    words = json.loads((WORDS / "kn.json").read_text(encoding="utf-8"))["svaram"]["from_english"]
    of_two = {"words": ("aunt", "sister-in-law", "lighthouse", "steamer", "rowboat", "rowing boat"), "on_cards": ("fed", "feed")}
    for where, which in of_two.items():
        rows = {word: (theirs, stands) for word, theirs, stands in words[where]}
        for word in which:
            theirs, stands = rows[word]
            there = [number for number, line in english.items() if re.search(rf"\b{word}", line, re.IGNORECASE)]
            assert there and all(re.search(stands, kannada[number]) for number in there) and re.search(stands, theirs), word
    assert not [line for line in lines_in("en").values() if re.search(r"\b(aunt|sister-in-law|lighthouse|steamer|rowboat|rowing boat)", line, re.IGNORECASE)]
