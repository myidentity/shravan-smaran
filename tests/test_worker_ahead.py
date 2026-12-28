"""Somebody asks for what comes later. Before "we haven't come to that yet" is said, the lines after hers are looked through for the place where the book tells it; of that place she is told, and never a word of what stands
there."""

import asyncio
import json
from types import SimpleNamespace

import pytest

from book.reading import WORDS
from tests.made_night import LAST, LINES, LINES_OF_TWO, TWO_FIRST, TWO_LAST, WHO, WHO_IN_TWO
from tests.made_second import SECOND_FIRST, SECOND_LAST, SECOND_LINES
from tests.stand_in import refused, written
from tests.where import three_words
from tests.worker_scene import Scene
from tests.worker_stand_ins import ANNA, BINA, NO_LINE_ANSWERS_IT, Sarvam, club_in, looks, notebook_of, now, play, press, proof, purse_in, stands_on
from worker import ahead
from worker.judge import Judge

EN, KN = (json.loads((WORDS / f"{code}.json").read_text(encoding="utf-8")) for code in ("en", "kn"))
YET = "We haven’t come to that yet. "
TODAY, HERE = YET + "Shall we read on, and find out together?", YET + "The book tells it further on in this milestone."
IN_TWO, NOWHERE = YET + "The book tells it in Milestone Two.", YET + "I cannot see it in the part of the book that is here."
NOT_TOLD = "The book hasn’t told us that yet."
COMES_LATER = looks(later=0.9, told=0.1)
QUESTION = "Does the well fill up?"


def there(*sure):
    """What comes back when it is asked, in three ways, whether the lines that were chosen do tell it: for one milestone, or for two. `sure`: the same for the three ways, or one for each."""
    three = [one if isinstance(one, tuple) else (one,) * 3 for one in sure]
    return SimpleNamespace(answers={f"there {k} {way}": SimpleNamespace(noul=one) for k, ways in enumerate(three) for way, one in enumerate(ways)}, usage=SimpleNamespace(input_tokens=300))


@pytest.fixture
def ask(tmp_path, made_night):
    """One question at a line; gives the judge's Answer. `ask.took`: the seconds of the last one."""
    db = club_in(tmp_path)

    def ask(sarvam, line=7, person=ANNA, way="ear", purse=None, night=made_night, ahead=True, question=QUESTION, stands=None):
        """`stands`: her line now, where that is not her furthest."""
        db.execute("UPDATE people SET line = ? WHERE id = ?", (stands or line, person))
        notebook = notebook_of(db, person)
        judge = Judge(sarvam, purse or purse_in(tmp_path), night, notebook)

        async def walk():
            began = now()
            answer = await judge.answer(notebook.ask(press(db, person, line=line, way=way)), question, ahead=ahead)
            ask.took = now() - began
            await asyncio.sleep(60)
            return answer

        return play(walk())

    return ask


def said(answer):
    return answer.kind, answer.text, answer.tells_at


# What she is told


@pytest.mark.parametrize("way", ["ear", "eye"])
@pytest.mark.parametrize(("line", "text"), [(9, HERE), (LAST, HERE), (TWO_FIRST, IN_TWO), (17, IN_TWO)])
def test_where_a_later_line_tells_it_she_is_told_in_which_milestone(ask, way, line, text):
    assert said(ask(Sarvam(checks=[COMES_LATER, stands_on({line: 0.9}), there(0.95)]), way=way)) == ("held", text, line)


def test_inside_the_second_milestone_the_same_place_is_further_on_in_this_one(ask):
    assert said(ask(Sarvam(checks=[COMES_LATER, stands_on({17: 0.9}), there(0.95)]), line=TWO_FIRST)) == ("held", HERE, 17)


def test_this_milestone_is_the_one_that_she_has_open_and_not_the_furthest_that_she_has_been_in(ask):
    """She hears Milestone One once more, and has been in the middle of Milestone Two."""
    assert said(ask(Sarvam(checks=[COMES_LATER, stands_on({19: 0.9}), there(0.95)]), line=16, stands=6)) == ("held", IN_TWO, 19)


def test_in_her_own_language_and_the_milestone_by_its_name_there(ask):
    fixed, two = KN["svaram"], KN["alone"]["nights"][1]
    for line, text in ((9, fixed["held_here"]), (17, fixed["held_in"].format(night=two)), (None, fixed["held_nowhere"])):
        checks = [COMES_LATER, stands_on({line: 0.9}), there(0.95)] if line else [COMES_LATER]
        assert said(ask(Sarvam(checks=checks), person=BINA)) == ("held", text, line)
    assert two in fixed["held_in"].format(night=two) and len({fixed[name] for name in ("held", "held_here", "held_in", "held_nowhere")}) == 4


def test_where_no_line_that_is_here_tells_it_she_is_told_that_it_cannot_be_seen_here(ask):
    sarvam = Sarvam(checks=[COMES_LATER, NO_LINE_ANSWERS_IT])
    assert said(ask(sarvam)) == ("held", NOWHERE, None) and len(sarvam.asked_to_check) == 2, "nothing was found that could be looked at once more"


def test_at_the_last_line_of_all_that_is_here_nothing_is_asked(ask):
    sarvam = Sarvam(checks=[COMES_LATER])
    assert said(ask(sarvam, line=TWO_LAST)) == ("held", NOWHERE, None) and len(sarvam.asked_to_check) == 1


# Only lines that do tell it


def test_the_lines_that_were_chosen_must_tell_it(ask):
    """"If the master beats me" was the surest line for "Does the teacher beat him?"."""
    assert said(ask(Sarvam(checks=[COMES_LATER, stands_on({9: 0.95}, none=0.01), there(0.64)]))) == ("held", NOWHERE, None)
    assert said(ask(Sarvam(checks=[COMES_LATER, stands_on({9: 0.95}, none=0.01), there(0.65)]))) == ("held", HERE, 9)


@pytest.mark.parametrize(("ways", "text"), [((0.9, 0.9, 0.2), HERE), ((0.2, 0.9, 0.9), HERE), ((0.97, 0.5, 0.4), NOWHERE)])
def test_that_is_asked_in_three_ways_and_their_middle_counts(ask, ways, text):
    sarvam = Sarvam(checks=[COMES_LATER, stands_on({9: 0.95}), there(ways)])
    assert ask(sarvam).text == text and len(sarvam.asked_to_check) == 3, "in one request"
    asked = sarvam.asked_to_check[2]["questions"]
    assert len(asked) == 3 and all(QUESTION in one["instructions"] and LINES["en"][9] in one["instructions"] for one in asked.values())


def test_a_milestone_is_found_by_all_its_lines_together(ask):
    """Three lines that tell it share the choice among them, and none is sure by itself."""
    sarvam = Sarvam(checks=[COMES_LATER, stands_on({16: 0.2, 17: 0.3, 18: 0.25, 19: 0.04}, none=0.1), there(0.9)])
    assert said(ask(sarvam)) == ("held", IN_TWO, 17)
    asked = sarvam.asked_to_check[2]
    theirs = LINES_OF_TWO["en"]
    assert f'"{theirs[16]} {theirs[17]} {theirs[18]}"' in asked["questions"]["there 0 0"]["instructions"], "the three together, in the book's order"
    assert theirs[20] not in repr(asked)


def test_beside_the_lines_that_were_chosen_stand_a_few_that_say_who_he_is(ask):
    """Three before each and one after it: "He hid it" alone says nothing of who, nor of what."""
    sarvam = Sarvam(checks=[COMES_LATER, stands_on({17: 0.9}), there(0.9)])
    ask(sarvam)
    state, near = sarvam.asked_to_check[2]["state"], range(14, 19)
    everything = LINES["en"] | LINES_OF_TWO["en"]
    assert [n for n, words in everything.items() if words in state] == list(near) and WHO_IN_TWO in state


def test_a_line_with_next_to_nothing_of_the_choice_is_not_held_up_as_the_answer(ask):
    """It would only stand in the way of the one that tells it."""
    sarvam = Sarvam(checks=[COMES_LATER, stands_on({16: 0.9, 17: 0.04}), there(0.9)])
    assert said(ask(sarvam)) == ("held", IN_TWO, 16)
    asked = sarvam.asked_to_check[2]["questions"]["there 0 0"]["instructions"]
    assert f'"{LINES_OF_TWO["en"][16]}"' in asked and LINES_OF_TWO["en"][17] not in asked


def test_of_two_milestones_that_tell_it_the_first_is_named(ask):
    both = stands_on({9: 0.2, 17: 0.6}, none=0.1)
    assert said(ask(Sarvam(checks=[COMES_LATER, both, there(0.9, 0.9)]))) == ("held", HERE, 9)
    assert said(ask(Sarvam(checks=[COMES_LATER, both, there(0.1, 0.9)]))) == ("held", IN_TWO, 17)
    assert said(ask(Sarvam(checks=[COMES_LATER, stands_on({9: 0.1, 17: 0.7}, none=0.1), there(0.9)]))) == ("held", IN_TWO, 17), "so little is no place"


@pytest.mark.parametrize("name", ["007", "004", "001", "022", "999", "a line"])
def test_a_line_that_is_not_after_hers_or_not_here_is_no_place(ask, name):
    """None of them was there to be chosen; this looks once more."""
    assert said(ask(Sarvam(checks=[COMES_LATER, stands_on({name: 0.9}), there(0.95)])))[1:] == (NOWHERE, None)


# What the model is given for it


def test_the_model_is_given_the_lines_after_hers_and_everybody_who_lives_in_them_and_what_she_has_heard_is_no_choice(ask):
    sarvam = Sarvam(checks=[COMES_LATER])
    ask(sarvam)
    asked = sarvam.asked_to_check[1]
    choice = asked["questions"]["line"]
    later = [f"{n:03}" for n in range(8, TWO_LAST + 1)]
    assert list(choice["criteria"]) == [*later, "none"] and QUESTION in choice["instructions"]
    assert WHO in asked["state"] and WHO_IN_TWO in asked["state"] and LINES["en"][8] in asked["state"] and LINES["en"][7] not in asked["state"]
    assert WHO_IN_TWO not in repr(sarvam.asked_to_write) and LINES["en"][8] not in repr(sarvam.asked_to_write), "and the one that writes is given nothing of it"


def test_a_long_rest_of_a_book_is_asked_in_stretches(ask, monkeypatch):
    monkeypatch.setattr("worker.told.LINES_AT_ONCE", 8)
    sarvam = Sarvam(checks=[COMES_LATER, NO_LINE_ANSWERS_IT, stands_on({17: 0.9}), there(0.9)])
    assert said(ask(sarvam)) == ("held", IN_TWO, 17) and [len(one["questions"]["line"]["criteria"]) for one in sarvam.asked_to_check[1:3]] == [9, 7]


def test_of_another_book_its_own_lines_are_looked_through_and_no_other(ask, two_books):
    sarvam = Sarvam(checks=[COMES_LATER, stands_on({SECOND_LAST: 0.9}), there(0.9)])
    assert said(ask(sarvam, line=SECOND_FIRST, night=two_books)) == ("held", HERE, SECOND_LAST)
    given = repr(sarvam.asked_to_check[1:])
    assert SECOND_LINES["en"][SECOND_LAST] in given and not [line for line in [*LINES["en"].values(), *LINES_OF_TWO["en"].values()] if line in given]


# A look that was not made is not "nowhere"


@pytest.mark.parametrize("checks", [
    [refused(500)], [(ahead.WITHIN + 0.1, stands_on({9: 0.9}))], [stands_on({9: 0.9}), refused(500)], [(1.2, stands_on({9: 0.9})), (1.2, there(0.95))], [ValueError("x")],
], ids=["an error", "too slow", "an error the second time", "too slow together", "no shape"])  # fmt: skip
def test_what_went_wrong_leaves_the_sentence_that_was_always_said(ask, checks):
    assert said(ask(Sarvam(checks=[COMES_LATER, *checks]))) == ("held", TODAY, None)
    assert ask.took <= 0.1 + ahead.WITHIN + 0.01


def test_without_money_for_it_too(ask, tmp_path, monkeypatch):
    real = ahead.where_told

    async def when_all_is_spent(*given):
        purse.limit = purse.spent()
        return await real(*given)

    purse = purse_in(tmp_path)
    monkeypatch.setattr("worker.judge.where_told", when_all_is_spent)
    sarvam = Sarvam(checks=[COMES_LATER])
    assert said(ask(sarvam, purse=purse)) == ("held", TODAY, None) and len(sarvam.asked_to_check) == 1


# For whom, and for which question


def test_whoever_does_not_ask_for_it_gets_the_old_sentence_and_nothing_is_paid(ask):
    sarvam = Sarvam(checks=[COMES_LATER])
    assert said(ask(sarvam, ahead=False)) == ("held", TODAY, None) and len(sarvam.asked_to_check) == 1


def test_a_question_about_the_book_itself_is_not_looked_for_in_its_lines(ask):
    sarvam = Sarvam(checks=[looks(itself=0.9, told=0.0, later=0.9), proof(tells=0.1)], writings=[written("It has a sequel.")])
    assert said(ask(sarvam)) == ("held", TODAY, None) and len(sarvam.asked_to_check) == 2


@pytest.mark.parametrize("way", ["ear", "eye"])
def test_what_the_book_has_not_told_yet_is_looked_for_too_and_only_a_place_changes_what_is_said(ask, way):
    between = [NO_LINE_ANSWERS_IT] if way == "eye" else []  # in writing the lines that she has read are asked first
    found = Sarvam(checks=[looks(told=0.1), *between, stands_on({17: 0.9}), there(0.9)])
    assert said(ask(found, way=way)) == ("held", IN_TWO, 17)
    for checks in ([NO_LINE_ANSWERS_IT], [stands_on({17: 0.9}), there(0.1)], [refused(500)]):
        assert said(ask(Sarvam(checks=[looks(told=0.1), *between, *checks]), way=way)) == ("not_told", NOT_TOLD, None)


def test_so_it_is_where_the_one_that_writes_found_no_line_that_tells_it(ask):
    """The check thought that one might."""
    sarvam = Sarvam(checks=[looks(told=0.6), stands_on({17: 0.9}), there(0.9)], writings=[written(NOT_TOLD)])
    assert said(ask(sarvam)) == ("held", IN_TWO, 17)


def test_where_a_line_of_hers_may_tell_it_and_the_answer_was_not_good_enough_nothing_later_is_looked_for(ask):
    """"We haven't come to that yet" would not be true."""
    sarvam = Sarvam(checks=[looks(told=0.5), proof(tells=0.1)])
    assert said(ask(sarvam)) == ("not_told", NOT_TOLD, None) and len(sarvam.asked_to_check) == 2


def test_a_real_answer_costs_no_look(ask):
    sarvam = Sarvam(checks=[looks()])
    assert ask(sarvam).kind == "answer" and len(sarvam.asked_to_check) == 1


# On its way to the page


@pytest.mark.parametrize("way", ["ear", "eye"])
def test_asked_aloud_the_page_learns_the_line_and_svaram_says_the_sentence_and_no_more(tmp_path, made_night, way):
    scene = Scene(tmp_path, made_night, way=way, sarvam=Sarvam(checks=[COMES_LATER, stands_on({9: 0.9}), there(0.95)]))

    async def walk():
        scene.start()
        await scene.says(QUESTION)
        await asyncio.sleep(30)

    play(walk())
    (answer,) = scene.of("answer")
    assert (answer.kind, answer.text, answer.tells_at) == ("held", HERE, 9)
    assert scene.synthesis.asked == ([(HERE, "en")] if way == "ear" else [])
    (row,) = answer.stored
    assert (row["kind"], row["answer"], row["rests_on"]) == ("held", HERE, None), "the store holds the sentence and no later line"


def test_an_answer_that_names_no_place_has_no_word_of_one(tmp_path, made_night):
    scene = Scene(tmp_path, made_night, sarvam=Sarvam(checks=[COMES_LATER]))

    async def walk():
        scene.start()
        await scene.says(QUESTION)
        await asyncio.sleep(30)

    play(walk())
    assert not hasattr(scene.of("answer")[0], "tells_at") and scene.of("answer")[0].text == NOWHERE


# No word of what stands there


def test_no_sentence_that_she_is_told_has_three_words_of_the_line_that_was_found(ask):
    everything = LINES["en"] | LINES_OF_TWO["en"]
    for line in range(8, TWO_LAST + 1):
        answer = ask(Sarvam(checks=[COMES_LATER, stands_on({line: 0.9}), there(0.95)]))
        assert answer.tells_at == line and not three_words(answer.text, everything[line])
        assert everything[line] not in repr(answer)


def test_the_look_for_three_words_finds_them():
    assert three_words("So: he hid it well.", "He hid it under the mat.") and not three_words("He hid.", "He hid it under the mat.")
