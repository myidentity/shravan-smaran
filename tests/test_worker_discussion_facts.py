"""A remark: into English, the three checks, when Svaram may put a fact right, and the words it does it with."""

import asyncio

import pytest

from book.reading import Night
from tests.made_night import LINES, WHO
from tests.stand_in import refused
from tests.worker_discussion_kit import LINE, here_with
from tests.worker_discussion_sarvam import HARMLESS, HID, Sarvam
from tests.worker_stand_ins import ANNA, now, play, purse_in, spend_everything
from worker.asking import OutOfMoney
from worker.discussion import facts as the_checks
from worker.discussion.facts import Facts
from worker.discussion.names import story_names
from worker.discussion.requests import Requests
from worker.discussion.told import CHOICE, YES_OR_NO
from worker.discussion.words import fact
from worker.handover import FACT as A_FACT
from worker.handover import REMARK, Said
from worker.not_met import not_met

BOTH = ("en", "kn")
THIS_WAY = "The book has it this way:"


@pytest.fixture
def facts(tmp_path, made_night):
    def facts(sarvam, purse=None):
        return Facts(Requests(sarvam, purse or purse_in(tmp_path)), made_night)

    return facts


@pytest.fixture
def asked_in(monkeypatch):
    """Sets how it is asked, in English and in Kannada, whether a remark tells a fact of the story."""
    return lambda en, kn: monkeypatch.setattr(the_checks, "CLAIM_ASKED", {"en": en, "kn": kn})


def settles(facts, sarvam, remark=HID, said_as=(HID, "en"), **here):
    """The line with which Svaram may put this remark right, or None. `said_as`: as it was heard, and in which language."""
    one = facts(sarvam)
    return play(one.what_settles(here_with(one.night, **here), remark, *said_as))


def test_a_fact_that_is_wrong_is_settled_by_the_books_line(facts):
    assert settles(facts, Sarvam()) == 5


@pytest.mark.parametrize(
    "scores",
    [
        {"claim": 0.49}, {"read": 0.89}, {"whole": 0.89}, {"right": 0.31}, {"line": 10},
        {"sure": 0.2, "none": 0.21},
    ],
)
def test_each_of_the_checks_alone_keeps_svaram_silent(facts, asked_in, scores):
    asked_in(YES_OR_NO, YES_OR_NO)
    assert settles(facts, Sarvam(**scores)) is None


def test_at_the_bars_themselves_it_is_put_right(facts, asked_in):
    asked_in(YES_OR_NO, YES_OR_NO)
    assert settles(facts, Sarvam(claim=0.5, read=0.9, whole=0.9, right=0.3, line=9, sure=0.21, none=0.2)) == 9


HID_KN = "ಶಾಮ ಅದನ್ನು ಬಾವಿಯಲ್ಲಿ ಬಚ್ಚಿಟ್ಟ."  # with his name misheard
IN_KANNADA = {"said_as": (HID_KN, "kn")}


A_FACT_OF_THE_STORY = (
    "it says, as a fact, what somebody or something of this story was, had, did, said or was called, right or wrong, however short "
    "it is; a vow, a custom or a belief of the story counts too."
)


def test_what_the_remark_alone_is_asked_with(facts, asked_in, made_night):
    """Beside a remark that names somebody the model must know that this is somebody of the story."""
    asked_in(YES_OR_NO, YES_OR_NO)
    sarvam = Sarvam()
    settles(facts, sarvam)
    asked = sarvam.asked("claim")[0]
    names = ", ".join(story_names(not_met(made_night, LINE)))
    assert asked["state"] == f"Who is who: {WHO}\nNames in the story: {names}\n" and "Shyam, " in names and "Bhika" not in names, "he comes in Night Two"
    assert asked["questions"]["claim"]["criteria"]["true"] == A_FACT_OF_THE_STORY


def test_or_with_the_same_beside_it_what_kind_of_remark_it_is(facts, asked_in):
    sarvam = Sarvam()
    asked_in(YES_OR_NO, CHOICE)
    settles(facts, sarvam)
    settles(facts, sarvam, **IN_KANNADA)
    (kind,), (claim,) = sarvam.asked("kind"), sarvam.asked("claim")
    assert kind["state"] == claim["state"] and list(kind["questions"]) == ["kind"]
    asked = kind["questions"]["kind"]
    assert asked["type"] == "choice" and HID in asked["instructions"]
    assert list(asked["criteria"]) == ["fact", "opinion", "own life", "question", "joke"] and asked["criteria"]["fact"] == A_FACT_OF_THE_STORY


@pytest.mark.parametrize("en, kn", [(YES_OR_NO, CHOICE), (CHOICE, YES_OR_NO)])
def test_a_remark_is_asked_about_in_the_way_of_the_language_in_which_it_was_said_and_in_no_other(facts, asked_in, en, kn):
    asked_in(en, kn)
    name = {YES_OR_NO: "claim", CHOICE: "kind"}
    for way, said_as in ((en, (HID, "en")), (kn, (HID_KN, "kn"))):
        sarvam = Sarvam()
        assert settles(facts, sarvam, said_as=said_as) == 5
        assert sorted(sarvam.names()) == sorted([name[way], "read", "whole"] + ["as_said"] * (said_as[1] == "kn"))
        assert settles(facts, Sarvam(**({"claim": 0.49} if way == YES_OR_NO else {"kind": "opinion"})), said_as=said_as) is None


@pytest.mark.parametrize("kind", ["opinion", "own life", "question", "joke"])
def test_only_the_likeliest_kind_counts_and_only_a_fact_of_the_story_goes_on(facts, asked_in, kind):
    asked_in(CHOICE, CHOICE)
    assert settles(facts, Sarvam(kind=kind, kind_sure=0.3)) is None
    assert settles(facts, Sarvam(kind="fact", kind_sure=0.3)) == 5, "there is no bar: each of the others has 0.175"


I_THINK = "I think Shyam cried because the key was in the well."


@pytest.mark.parametrize("sure, line", [(0.95, 5), (0.8, 5), (0.79, None)])
def test_an_opinion_in_which_something_of_the_story_is_told_wrong_is_put_right(facts, sure, line):
    sarvam = Sarvam(kind="opinion", behind=sure)
    assert settles(facts, sarvam, I_THINK, (I_THINK, "en")) == line
    (kind,), (behind,) = sarvam.asked("kind"), sarvam.asked("behind")
    assert behind["state"] == kind["state"], "beside the names of the story, and no line of it"
    asked = behind["questions"]["behind"]
    assert asked["type"] == "noul" and I_THINK in asked["instructions"] and "guesses at what somebody in the story thinks" in asked["criteria"]["false"]


@pytest.mark.parametrize("scores", [{"read": 0.89}, {"whole": 0.89}, {"right": 0.31}, {"line": 10}, {"sure": 0.2, "none": 0.21}, {"kind": "own life"}, {"kind": "question"}, {"kind": "joke"}])
def test_it_is_asked_only_where_nothing_but_the_opinion_keeps_svaram_silent(facts, scores):
    sarvam = Sarvam(**{"kind": "opinion", "behind": 0.99} | scores)
    assert settles(facts, sarvam, I_THINK, (I_THINK, "en")) is None and sarvam.asked("behind") == []


def test_of_a_fact_and_of_what_was_not_said_in_english_it_is_not_asked(facts):
    sarvam = Sarvam(behind=0.99)
    assert settles(facts, sarvam) == 5 and sarvam.asked("behind") == []
    sarvam = Sarvam(kind="opinion", behind=0.99)
    assert settles(facts, sarvam, **IN_KANNADA) is None and sarvam.asked("behind") == []


def test_if_that_goes_wrong_svaram_is_silent(facts):
    assert settles(facts, Sarvam(kind="opinion", behind=0.99, goes_wrong={"behind": ValueError("no")})) is None


def test_every_language_that_people_read_in_has_its_way(made_night):
    assert set(the_checks.CLAIM_ASKED) == {*BOTH, "hi"} and set(the_checks.CLAIM_ASKED.values()) <= {YES_OR_NO, CHOICE}


JAGGERY = "I stole some jaggery from the kitchen once, and my mother gave me such a slap."


@pytest.mark.parametrize("way", [YES_OR_NO, CHOICE])
def test_a_memory_is_not_put_right_although_every_check_says_so_and_nothing_is_asked(facts, asked_in, way):
    asked_in(way, way)
    for said_as in ((JAGGERY, "en"), (HID_KN, "kn")):
        sarvam = Sarvam()
        assert settles(facts, sarvam, JAGGERY, said_as) is None and sarvam.names() == []
        assert settles(facts, sarvam, "She gave him such a slap.", said_as) == 5


@pytest.mark.parametrize("scores", [{"as_said": 0.89}, {"right_as_said": 0.31}])
def test_what_was_not_said_in_english_must_be_wrong_as_it_was_said_too(facts, scores):
    assert settles(facts, Sarvam(**scores), **IN_KANNADA) is None
    assert settles(facts, Sarvam(**scores)) == 5, "what was said in English is not asked again"
    assert settles(facts, Sarvam(as_said=0.9, right_as_said=0.3), **IN_KANNADA) == 5


def test_it_is_asked_once_more_with_the_whole_night_and_as_it_was_heard(facts):
    sarvam = Sarvam()
    assert settles(facts, sarvam, **IN_KANNADA) == 5
    (asked,), whole = sarvam.asked("as_said"), sarvam.asked("whole")[0]
    assert asked["state"] == whole["state"] and LINES["en"][13] in asked["state"]
    assert {name: question["instructions"] for name, question in asked["questions"].items()} == {
        name: whole["questions"][name]["instructions"].replace(HID, HID_KN) for name in ("wrong", "right")
    }


@pytest.mark.parametrize("scores", [HARMLESS, {"claim": 0.49, "kind": "joke"}, {"line": 10}, {"right": 0.31}, {"before": 0.5}])
def test_what_is_not_put_right_anyway_is_not_asked_once_more(facts, scores):
    sarvam = Sarvam(**scores)
    assert settles(facts, sarvam, **IN_KANNADA, said=EARLIER) is None
    assert sarvam.asked("whole") and not sarvam.asked("as_said")


EARLIER = (Said(1, ANNA, REMARK, HID), Said(2, None, A_FACT, "The book has it as under the mat.\nHe hid it.", 5, 1))


def test_a_mistake_that_was_put_right_already_is_not_put_right_again(facts):
    sarvam = Sarvam(before=0.5)
    assert settles(facts, sarvam, said=EARLIER) is None
    asked = sarvam.asked("read")[0]["questions"]["before_0"]
    assert asked["instructions"] == (
        f'A friend said: "{HID}" and was told: "The book has it as under the mat." Does "{HID}" have that very same fact wrong again?'
    )
    assert settles(facts, Sarvam(before=0.49), said=EARLIER) == 5


@pytest.mark.parametrize("name", ["claim", "kind", "read", "whole", "as_said"])
@pytest.mark.parametrize("wrong", [refused(429), refused(500), ValueError("x"), 4.1])
def test_a_check_that_is_refused_failed_or_silent_keeps_svaram_silent(facts, asked_in, name, wrong):
    asked_in(YES_OR_NO, CHOICE if name == "kind" else YES_OR_NO)
    assert settles(facts, Sarvam(goes_wrong={name: wrong}), **IN_KANNADA) is None


def test_the_three_checks_are_asked_at_the_same_moment(facts):
    sarvam = Sarvam(goes_wrong={name: 1.0 for name in ("claim", "kind", "read", "whole")})
    one = facts(sarvam)

    async def walk():
        began = now()
        await one.what_settles(here_with(one.night), HID, HID, "en")
        return now() - began

    assert play(walk()) == pytest.approx(1.0) and len(sarvam.asked_to_check) == 3


LIKED = "The well is best of all."


def test_two_talks_at_one_moment_ask_more_than_sarvam_takes_and_nobody_harmless_is_put_right(facts):
    """Each asks for three things at once, and Sarvam refuses the sixth. It is asked once more; refused again, it is silence."""
    sarvam = Sarvam(of={"best of all": HARMLESS})
    one, other = facts(sarvam), facts(sarvam)

    async def walk():
        here = here_with(one.night)
        both = one.what_settles(here, HID, HID, "en"), other.what_settles(here, LIKED, LIKED, "en")
        return await asyncio.gather(*both)

    assert play(walk()) == [5, None] and (sarvam.most_at_once, sarvam.too_many) == (5, 1)
    long = Sarvam(goes_wrong={name: 2.0 for name in ("claim", "kind", "read", "whole")})
    one, other = facts(long), facts(long)

    async def crowded():
        here = here_with(one.night)
        return await asyncio.gather(one.what_settles(here, HID, HID, "en"), other.what_settles(here, HID, HID, "en"))

    assert play(crowded()) == [5, None] and long.too_many == 2


def test_only_the_checks_see_a_line_after_the_discussions(facts):
    sarvam = Sarvam()
    one = facts(sarvam)
    play(one.what_settles(here_with(one.night), HID, HID_KN, "kn"))
    play(one.into_english(here_with(one.night), "ಹೌದು, ಸರಿ.", "kn"))
    later = [LINES["en"][number] for number in range(10, 14)]
    for name, request in sarvam.asked_to_check + sarvam.asked_to_write:
        assert any(line in repr(request) for line in later) == (name in ("whole", "as_said")), name
    assert "009\tThe well filled to the brim." in sarvam.asked("read")[0]["state"]


def test_the_money_that_is_out_is_told(facts, tmp_path):
    one = facts(Sarvam(), spend_everything(tmp_path))
    with pytest.raises(OutOfMoney):
        play(one.what_settles(here_with(one.night), HID, HID, "en"))


def test_a_night_too_long_for_one_choice_is_asked_about_in_stretches(facts, made_night, monkeypatch):
    monkeypatch.setattr("worker.discussion.told.MOST_CHOICES", 8)
    sarvam = Sarvam(line=9)
    assert settles(facts, sarvam) == 9
    questions = sarvam.asked("whole")[0]["questions"]
    numbers = [list(question["criteria"]) for name, question in questions.items() if name.startswith("line")]
    assert numbers == [[f"{n:03d}" for n in range(1, 8)] + ["none"], [f"{n:03d}" for n in range(8, 14)] + ["none"]]


# Into English.


def test_english_stays_as_it_was_heard_but_for_a_misheard_name(facts):
    sarvam = Sarvam()
    one = facts(sarvam)
    assert play(one.into_english(here_with(one.night), "Sham hid it.", "en")) == "Shyam hid it."
    assert sarvam.asked_to_write == []


def test_another_language_is_put_into_english(facts):
    sarvam = Sarvam(english={"ಅವನು ಬಚ್ಚಿಟ್ಟ.": "Siam hid it."})
    one = facts(sarvam)
    assert play(one.into_english(here_with(one.night), "ಅವನು ಬಚ್ಚಿಟ್ಟ.", "kn")) == "Shyam hid it."
    asked = sarvam.asked("english")[0]["messages"][0]["content"]
    assert "aloud in Kannada" in asked and "Shyam, Bayo" in asked and asked.endswith("What was said: ಅವನು ಬಚ್ಚಿಟ್ಟ.\n")


def test_the_instruction_is_no_english_of_what_was_said(facts):
    """A model has given the names of the story back, and what was said behind them. It would stand on a card."""
    echo = 'Who is who in the story they have heard: "I" in the lines is Shyam. Her, to help, daughter, was there not?'
    one = facts(Sarvam(english={"ಮಗಳು ಇರಲಿಲ್ವಾ?": echo}))
    with pytest.raises(LookupError):
        play(one.into_english(here_with(one.night), "ಮಗಳು ಇರಲಿಲ್ವಾ?", "kn"))


def test_what_did_not_come_in_english_is_asked_for_once_more_and_then_given_up(facts):
    sarvam = Sarvam(english={"ಹೌದು": "ಹೌದು"})
    one = facts(sarvam)
    with pytest.raises(LookupError):
        play(one.into_english(here_with(one.night), "ಹೌದು", "kn"))
    assert len(sarvam.asked("english")) == 2


# The words.


def test_what_is_said_is_the_books_own_line_and_no_word_of_a_model(made_night):
    said = fact(made_night, 5, BOTH)
    assert (said.kind, said.line, said.quotes) == ("fact", 5, {code: LINES[code][5] for code in BOTH})
    assert said.texts == {"en": THIS_WAY, "kn": "ಪುಸ್ತಕದಲ್ಲಿ ಅದು ಹೀಗಿದೆ:"}
    assert said.spoken("en") == said.english == f"{THIS_WAY} “He hid it under the mat.”", "the book speaks here, not Svaram"
    assert said.spoken("kn") == f"ಪುಸ್ತಕದಲ್ಲಿ ಅದು ಹೀಗಿದೆ: “{LINES['kn'][5]}”"


def test_nobody_is_told_who_the_we_of_the_book_is():
    """A model once made it "Shyam and Shyam's mother had not yet been born at that time", and its proof let that pass."""
    assert fact(Night(), 198, ("en",)).spoken("en") == f"{THIS_WAY} “At that time, we had not yet been born.”"


def test_a_harmless_remark_is_not_put_right(facts):
    assert settles(facts, Sarvam(of={"best of all": HARMLESS}), LIKED) is None


def test_requests_that_are_under_way_can_be_ended(facts):
    sarvam = Sarvam(goes_wrong={"read": 3.0})
    one = facts(sarvam)

    async def walk():
        asking = asyncio.create_task(one.what_settles(here_with(one.night), HID, HID, "en"))
        await asyncio.sleep(0.5)
        await one.requests.close()
        await asyncio.wait({asking})

    play(walk())
