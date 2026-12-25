"""What is said aloud of a card, and which files are made of it: once, for the cards that are given, in every language that can be chosen."""

import asyncio
import shutil

import pytest

from book.cards import GIVEN, LONGEST, TOGETHER, Card, cards_file, load_cards, sound_file, write_cards
from book.languages import LANGUAGES
from book.prices import speech_cost
from book.reading import Night
from book.sarvam import NotBilled
from book.say import MOST_CHARACTERS, request_for
from tests.made_cards import CARDS
from tests.made_night import LINES
from tests.smaran_stand_ins import CardModels
from tests.stand_in import refused, spoken
from tests.worker_stand_ins import AT_ONCE, purse_in
from worker.smaran import at_once
from worker.smaran.voices import say_them, said_of, to_be_said


@pytest.fixture
def night(tmp_path, made_night):
    """The made-up night with its five cards, and no sound of any."""
    texts, sounds = tmp_path / "texts", tmp_path / "sounds"
    shutil.copytree(made_night.folder, texts)
    shutil.copytree(made_night.sounds, sounds, ignore=shutil.ignore_patterns("card-*"))
    return Night(folder=texts, sounds=sounds, part=made_night.part)


def test_the_front_says_the_question_and_the_back_everything_that_stands_on_it():
    card = Card(**CARDS[0])
    assert said_of(card, "front", "en", LINES["en"][5]) == "Where did Shyam hide the key?"
    assert said_of(card, "front", "kn", LINES["kn"][5]) == "ಶ್ಯಾಮ ಕೀಲಿಯನ್ನು ಎಲ್ಲಿ ಬಚ್ಚಿಟ್ಟ?"
    assert said_of(card, "back", "en", LINES["en"][5]) == (
        "A hidden key. Shyam hid the key under the mat. Shyam’s mother saw that the mat had moved. He hid it under the mat."
    )
    assert said_of(card, "back", "kn", LINES["kn"][5]) == (
        "ಬಚ್ಚಿಟ್ಟ ಕೀಲಿ. ಶ್ಯಾಮ ಕೀಲಿಯನ್ನು ಚಾಪೆಯ ಕೆಳಗೆ ಬಚ್ಚಿಟ್ಟ. ಚಾಪೆ ಸರಿದಿರುವುದನ್ನು ಶ್ಯಾಮನ ತಾಯಿ ನೋಡಿದಳು. ಅದನ್ನು ಚಾಪೆಯ ಕೆಳಗೆ ಬಚ್ಚಿಟ್ಟ."
    )


@pytest.mark.parametrize("title", ["Why?", "Mother!", "She said, “Go.”", "ಅವಳು ನಕ್ಕಳು।", '"What work?"'])
def test_what_has_a_mark_of_its_own_gets_no_second_one(title):
    card = Card(1, 5, {"en": "A?"}, {"en": title}, [{"en": "Shyam ran"}])
    assert said_of(card, "back", "en", "He ran!'") == f"{title} Shyam ran. He ran!'"


def test_both_sides_of_the_three_that_are_given_are_said_in_every_language(night):
    todo = to_be_said(night)
    assert [(one.number, one.side, one.language) for one in todo] == [
        (number, side, language) for number in (1, 3, 4) for side in ("front", "back") for language in ("en", "kn")
    ], "2 was dropped, and 5 is one too many"
    assert todo[2].path == sound_file(night.sounds, "en", 1, "back") and todo[2].text.endswith(LINES["en"][5])


async def test_nothing_is_made_twice_and_what_is_missing_is_made_alone(night, tmp_path):
    models = CardModels()
    assert await say_them(to_be_said(night), models, purse_in(tmp_path)) == []
    assert len(models.asked_to_say) == 12 and to_be_said(night) == []
    assert all(night.card_sound(language, n, side) for language in ("en", "kn") for n in (1, 3, 4) for side in ("front", "back"))
    sound_file(night.sounds, "kn", 3, "back").unlink()
    [missing] = to_be_said(night)
    assert (missing.number, missing.side, missing.language) == (3, "back", "kn")


async def test_never_more_than_four_are_said_at_once(night, tmp_path):
    models = CardModels()
    await say_them(to_be_said(night), models, purse_in(tmp_path))
    assert (models.most_at_once, models.too_many) == (at_once.MOST, 0) and at_once.MOST == 4 < AT_ONCE


@pytest.mark.parametrize("bad", [refused(500), spoken(b"no sound"), asyncio.TimeoutError()])
async def test_one_that_does_not_come_keeps_no_other_back(night, tmp_path, bad):
    todo = to_be_said(night)
    failed = await say_them(todo, CardModels(voices=[bad]), purse_in(tmp_path))
    assert len(failed) == 1 and to_be_said(night) == failed
    assert not list(night.sounds.rglob("half-*"))


async def test_a_refusal_ends_it(night, tmp_path):
    models = CardModels(voices=[refused(401)] * 12)
    with pytest.raises(NotBilled):
        await say_them(to_be_said(night), models, purse_in(tmp_path))
    assert len(models.asked_to_say) < 12


def test_the_longest_card_there_can_be_is_said_in_one_request_and_three_of_them_cost_less_than_five_rupees(night):
    def letters(part, many=None):
        return {"en": "a" * (many or LONGEST[part]), "kn": "ಅ" * (many or LONGEST[part])}

    longest = Card(1, 5, letters("question"), letters("title"), [letters("point", TOGETHER // 3)] * 3)
    lengths = {}
    for language in ("en", "kn"):
        for side in ("front", "back"):
            text = said_of(longest, side, language, letters("line")[language])
            lengths[side, language] = len(request_for(text, LANGUAGES[language])["text"])
    assert lengths["back", "en"] == 32 + 180 + 90 + 5 + 4, "each closed by a full stop, and a space between"
    assert max(lengths.values()) <= MOST_CHARACTERS
    assert GIVEN * speech_cost(sum(lengths.values())) < 5


def test_when_a_card_is_dropped_later_only_the_one_that_moves_up_is_still_to_be_said(night, tmp_path):
    asyncio.run(say_them(to_be_said(night), CardModels(), purse_in(tmp_path)))
    path = cards_file(night.part, night.folder)
    write_cards(path, [Card(**{**vars(card), "dropped": card.number in (2, 3)}) for card in load_cards(path)])
    again = Night(folder=night.folder, sounds=night.sounds, part=night.part)
    assert {one.number for one in to_be_said(again)} == {5}
