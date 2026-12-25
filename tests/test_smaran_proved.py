"""The check of a card: first by code, then by the model that checks, one request a card."""

from dataclasses import replace

import pytest

from book.sarvam import NotBilled
from tests.made_night import LINES, WHO
from tests.smaran_stand_ins import CardModels, a_card, cards
from tests.stand_in import refused
from tests.worker_stand_ins import purse_in
from worker.smaran.given import for_the_part
from worker.smaran.proved import proved
from worker.smaran.written import read_cards


@pytest.fixture
def prove(tmp_path, made_night):
    """Checks the first of four cards, which is as the test says. Gives the card as it is kept, or None."""
    whole = for_the_part(made_night, ("en", "kn"))
    given = replace(whole, count=4, author={n: line for n, line in whole.author.items() if n <= 9})

    async def _prove(checks=(), doubts=None, **other):
        _prove.models = CardModels(checks=checks, doubts=doubts)
        answer = cards(a_card(**other), *(a_card(n) for n in range(1, 4)))
        [card, *_] = read_cards(answer.choices[0].message.content, given)
        return await proved(card, given, _prove.models, purse_in(tmp_path))

    _prove.given = given
    return _prove


async def test_a_good_card_is_kept_after_one_request_with_the_same_lines_in_english(prove):
    card = await prove(many=3)
    [asked] = prove.models.asked_to_check
    assert (len(card.points), card.line) == (3, 5)
    assert asked["model"] == "sarvam-prism" and asked["state"] == prove.given.state and WHO in asked["state"]
    said = [question["instructions"] for question in asked["questions"].values()]
    first, second = "Shyam hid key 1 at one.", "Shyam hid key 2 at one."
    assert f'A small card about this story says: "{first}" Do the lines tell this, of the same person or thing?' in said
    assert any(text.startswith(f'Does "{second}" add a wish, a fear, a reason') for text in said)
    assert f'A card asks: "What did Shyam do at one?" and says: "{first} {second} Shyam hid key 3 at one." Does that answer the question?' in said
    assert len(said) == 2 * 3 + 1


LINE = LINES["mr"][5]


@pytest.mark.parametrize("words", [LINE, f"“{LINE}”", f"'{LINE[:-1]}", "मराठी", f' "{LINE}'])
async def test_a_quote_stands_word_for_word_but_for_the_marks_at_its_ends(prove, words):
    assert await prove(words=words) is not None


@pytest.mark.parametrize(
    "line, words",
    [
        (5, "ओळ 5 मराठि."),  # one letter changed
        (5, "ओळ 5 मराठ"),  # its last sign is missing
        (5, "ओळ मराठी"),  # not an unbroken piece
        (5, LINES["mr"][6]),  # it stands in another line
        (10, LINES["mr"][10]),  # after the last line that was heard
        (3, LINES["mr"][3]),  # before the part's first line: nobody heard it
        (99, LINE),
        (5, "“”"),
        (5, " "),
    ],
)
async def test_a_card_whose_quote_does_not_stand_in_a_line_of_hers_is_dropped_before_anything_is_paid(prove, line, words):
    assert await prove(quote={"line": line, "words": words}) is None
    assert prove.models.asked_to_check == []


GOOD = [{"en": f"Shyam hid key {n}.", "kn": f"ಶ್ಯಾಮ ಬಚ್ಚಿಟ್ಟ {n}."} for n in (1, 2)]


@pytest.mark.parametrize(
    "text",
    [
        "It was hidden.",
        "This was the key.",
        "Shyam hid the key. That made her laugh.",
        "Shyam asked why! 'It opens the well.'",
        "“It's a key,” she said.",
    ],
)
async def test_a_point_with_a_sentence_that_names_nobody_goes_and_is_not_asked_about(prove, text):
    bad = {"en": text, "kn": "ಶ್ಯಾಮ."}
    card = await prove(points=[GOOD[0], bad, GOOD[1]])
    assert [point["en"] for point in card.points] == [point["en"] for point in GOOD]
    assert text not in prove.models.everything_asked
    assert await prove(points=[GOOD[0], bad]) is None and prove.models.asked_to_check == []


@pytest.mark.parametrize("text", ["Shyam hid it. Its colour was brass.", "Shyam saw that. Mother saw this too."])
async def test_these_words_may_stand_anywhere_else(prove, text):
    assert len((await prove(points=[*GOOD, {"en": text, "kn": "ಶ್ಯಾಮ."}])).points) == 3


TELLS, ADDS, ANSWERS = 'says: "Shyam hid key 2.', 'Does "Shyam hid key 2.', "Does that answer"


@pytest.mark.parametrize(
    "doubt, sure, stays",
    [(TELLS, 0.5, True), (TELLS, 0.49, False), (ADDS, 0.49, True), (ADDS, 0.5, False)],
)
async def test_a_point_stays_if_the_lines_tell_it_and_it_adds_nothing(prove, doubt, sure, stays):
    third = {"en": "Shyam laughed.", "kn": "ಶ್ಯಾಮ ನಕ್ಕ."}
    card = await prove(points=[*GOOD, third], doubts={doubt: sure})
    assert [point["en"] for point in card.points] == ["Shyam hid key 1.", *(["Shyam hid key 2."] if stays else []), "Shyam laughed."]
    assert ((await prove(points=GOOD, doubts={doubt: sure})) is not None) == stays, "fewer than two points are no card"


@pytest.mark.parametrize("sure, stays", [(0.5, True), (0.49, False)])
async def test_a_card_that_does_not_answer_its_question_is_dropped(prove, sure, stays):
    assert ((await prove(doubts={ANSWERS: sure})) is not None) == stays


async def test_a_check_that_broke_off_is_asked_once_more_and_one_refused_twice_ends_the_making(prove):
    assert await prove(checks=[refused(500)]) is not None
    with pytest.raises(NotBilled):
        await prove(checks=[refused(429), refused(429)])
    assert len(prove.models.asked_to_check) == 2


def packed(*english):
    """Several sentences in each of the model's points, as it likes to give them."""
    return [{"en": text, "kn": " ".join(f"ಶ್ಯಾಮ {'ಅಆಇಈಉ'[n]}." for n in range(text.count(".")))} for text in english]


async def test_each_sentence_is_a_point_of_its_own_and_a_wrong_one_costs_only_itself(prove):
    points = packed("Shyam hid the key. Shyam did three rounds.", "Mother saw the mat. Mother laughed.")
    card = await prove(points=points, doubts={'says: "Shyam did three rounds.': 0.2})
    assert [point["en"] for point in card.points] == ["Shyam hid the key.", "Mother saw the mat.", "Mother laughed."]
    assert [point["kn"] for point in card.points] == ["ಶ್ಯಾಮ ಅ.", "ಶ್ಯಾಮ ಅ.", "ಶ್ಯಾಮ ಆ."]


async def test_a_card_has_three_short_lines_at_most_and_these_must_answer_its_question(prove):
    points = packed("Shyam hid the key. Shyam ran. Shyam slept.", "Mother saw the mat. Mother laughed.")
    card = await prove(points=points)
    assert [point["en"] for point in card.points] == ["Shyam hid the key.", "Shyam ran.", "Shyam slept."]
    asked = [question["instructions"] for request in prove.models.asked_to_check for question in request["questions"].values()]
    assert any('says: "Shyam hid the key. Shyam ran. Shyam slept." Does that answer' in text for text in asked)
    assert await prove(points=points, doubts={'says: "Shyam hid the key. Shyam ran. Shyam slept." Does that answer': 0.3}) is None


async def test_who_she_is_must_stand_right_before(prove):
    points = packed("Mother saw the mat. She laughed.", "Shyam hid the key. Shyam ran.")
    whole = await prove(points=points)
    assert [point["en"] for point in whole.points] == ["Mother saw the mat.", "She laughed.", "Shyam hid the key."]
    without = await prove(points=points, doubts={'says: "Mother saw the mat.': 0.1})
    assert [point["en"] for point in without.points] == ["Shyam hid the key.", "Shyam ran."]


async def test_sentences_that_are_not_the_same_in_each_language_stay_together(prove):
    card = await prove(points=[{"en": "Shyam hid it. Mother laughed.", "kn": "ಶ್ಯಾಮ ನಕ್ಕ."}, *GOOD])
    assert card.points[0]["en"] == "Shyam hid it. Mother laughed."
