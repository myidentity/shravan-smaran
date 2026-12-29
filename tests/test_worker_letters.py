"""A letter's road into another reader's language, with a made-up Sarvam that is late, silent, too busy and wrong. Nothing is paid."""

import asyncio
import json
import logging
from itertools import count

import httpx
import pytest

from server.limits import Limits
from tests.letters_lines import NEW
from tests.stand_in import refused, written
from tests.test_worker_written import Desk
from tests.worker_stand_ins import Sarvam, now, play, purse_in
from worker import letters as letters_module
from worker.letter import asked_to_put_a_letter, words_given, words_in_it
from worker.letters import Put
from worker.spending import Payer

SENT, CAME = "Shyam was shy, like zibbledorf.", "ಶ್ಯಾಮ್ ನಾಚಿಕೊಂಡಿದ್ದ, ಝಿಬಲ್ ಹಾಗೆ."
WITHOUT_THE_NAME, ONE_MORE = "ಅವನು ನಾಚಿಕೊಂಡಿದ್ದ.", "ಶ್ಯಾಮ್ ಮತ್ತು ಸಾವಿತ್ರಿ ನಾಚಿಕೊಂಡಿದ್ದರು."
TASK = "You translate a short message from English into Kannada."
MEERA = Payer("entry-x-own-1", "entry-x-club")
FAILED, NOT_TRIED, SPENT = Put(None, True, False), Put(None, False, False), Put(None, False, True)
RIGHT = Put(CAME, True, False)


class Wire(Sarvam):
    """The made-up Sarvam, which notes when each request was sent."""

    def __init__(self, *writings):
        super().__init__(writings=writings)
        self.sent_at = []

    async def _write(self, **request):
        self.sent_at.append(now())
        return await super()._write(**request)


@pytest.fixture
def road(tmp_path, made_night):
    """Run `walk(put, desk)` with a road at whose end stands this Sarvam; gives back what the walk gave."""

    stores = count()

    def run(sarvam, walk=None, **with_it):
        folder = tmp_path / f"store-{next(stores)}"
        folder.mkdir()

        async def whole():
            desk = Desk(folder, made_night, sarvam=sarvam, purse=purse_in(tmp_path), **with_it)

            async def put(words=SENT, source="en", target="kn", friends=(), payer=MEERA):
                return await desk.answers.letters.put(words, source, target, friends, payer)

            try:
                return await (walk(put, desk) if walk else put())
            finally:
                await desk.answers.close()

        return play(whole())

    return run


def rows(folder):
    return [json.loads(row) for row in (folder / "ledger.jsonl").read_text().splitlines()]


def test_a_letter_comes_in_the_readers_language(road, tmp_path):
    sarvam = Wire(written(CAME))
    assert road(sarvam) == RIGHT
    assert len(sarvam.asked_to_write) == 1 and sarvam.asked_to_check == [], "no model checks it"
    first, second = rows(tmp_path)
    assert (first["letters"], first["letters_club"], second["amount"]) == (MEERA.person, MEERA.club, "100 + 20 tokens")


def test_the_request_is_the_measured_task_with_the_letter_and_the_names_in_it_and_nothing_else(road, made_night):
    sarvam = Wire(written("ಮೀರಾ, ಆಲದ ಮರ!"))
    road(sarvam, lambda put, desk: put("Meera, the banyan tree!", friends=("Meera", "Nikhil", "Tre", "")))
    (request,) = sarvam.asked_to_write
    words = words_given(made_night, "en", "kn")
    assert request["messages"] == asked_to_put_a_letter("Meera, the banyan tree!", "en", "kn", words, ("Meera",))
    assert (request["model"], request["temperature"], request["reasoning_effort"]) == ("sarvam-105b-conversations", 0.2, None)
    assert "ಆಲದ ಮರ" in request["messages"][0]["content"] and "Nikhil" not in repr(request) and "Tre," not in repr(request)
    assert not any(line in repr(request) for language in ("en", "kn") for line in made_night.lines(language).values())


def test_from_kannada_the_books_words_are_handed_over_too(road):
    sarvam = Wire(written("The banyan tree!"))
    assert road(sarvam, lambda put, desk: put("ಆಲದ ಮರ!", "kn", "en")).words == "The banyan tree!"
    assert "ಆಲದ ಮರ = banyan" in sarvam.asked_to_write[0]["messages"][0]["content"]


def handed(road, letter, source):
    """The line of the request in which words are handed over, or an empty one."""
    sarvam = Wire(written("The banyan tree!" if source == "kn" else "ಆಲದ ಮರ!"))
    road(sarvam, lambda put, desk: put(letter, source, {"en": "kn", "kn": "en"}[source]))
    lines = sarvam.asked_to_write[0]["messages"][0]["content"].splitlines()
    return next((line for line in lines if line.startswith("These are written so")), "")


@pytest.mark.parametrize("letter", [
    "I fed the cat, and then I had to feed the dog.", "Three rounds of cards!", "What a shame, I missed it.", "I am ashamed of it.", "Nobody should commit sin.",
])  # fmt: skip
def test_the_words_that_only_a_card_needs_are_handed_to_no_letter_in_english(road, letter):
    """In a card they are the book's, in a letter everyday words: the cat was suckled, and three rounds of cards went round a shrine."""
    assert handed(road, letter, "en") == ""


@pytest.mark.parametrize("letter", ["ಅಯ್ಯೋ ಪಾಪ!", "ನನಗೆ ಅವನ ಮೇಲೆ ಪಾಪ ಅನಿಸಿತು."])
def test_a_cry_of_pity_is_not_handed_the_word_for_a_sin(road, letter):
    """ "Oh, poor thing!" came as "what a sin!"."""
    assert handed(road, letter, "kn") == ""


@pytest.mark.parametrize(("letter", "word"), [("ನನಗೆ ಈಗಲೂ ನಾಚಿಕೆ ಆಗುತ್ತೆ.", "ನಾಚಿಕೆಪಡು = ashamed"), ("ಶ್ಯಾಮನ ಅಕ್ಕ ಮರಕ್ಕೆ ಸುತ್ತು ಹಾಕಿದಳು.", "ಪ್ರದಕ್ಷಿಣೆ = rounds")])
def test_from_kannada_the_others_of_them_go_along(road, letter, word):
    """Without them who was ashamed came as shy, and who went round the tree tied a rope around it."""
    assert word in handed(road, letter, "kn")


@pytest.mark.parametrize(("source", "letter"), [(source, letter) for source, rows in NEW.items() for _, letter, _ in rows])
def test_the_measured_letters_are_handed_nothing_that_did_harm(road, source, letter):
    """In those twenty-four stand the everyday words that the words file has for the cards."""
    row = handed(road, letter, source)
    assert "sin" not in row and (source == "kn" or not any(word in row for word in ("shame", "fed", "feed", "rounds")))


@pytest.mark.parametrize(("source", "target"), [("en", "kn"), ("kn", "en")])
def test_a_letter_is_given_the_same_words_as_what_is_said_aloud(road, made_night, source, target):
    letter = {"en": "She was ashamed of the vow, the banyan and three rounds.", "kn": "ಆಲದ ಮರ, ವ್ರತ, ನಾಚಿಕೆ, ಪಾಪ, ಸುತ್ತು."}[source]
    row = handed(road, letter, source).removeprefix("These are written so: ").removesuffix(".")
    assert row.split(", ") == words_in_it(letter, source, words_given(made_night, source, target))


@pytest.mark.parametrize(("source", "letter", "word"), [
    ("en", "We had a banyan too.", "banyan = ಆಲದ ಮರ"), ("kn", "ನಮ್ಮಲ್ಲೂ ಆಲದ ಮರ ಇತ್ತು.", "ಆಲದ ಮರ = banyan"),
    ("en", "She kept her vow.", "vow = ವ್ರತ"), ("kn", "ನನ್ನ ಅಜ್ಜಿ ವ್ರತ ಮಾಡ್ತಿದ್ರು.", "ವ್ರತ = vow"), ("en", "My aunt told me.", "aunt = ಅತ್ತೆ"),
])  # fmt: skip
def test_the_books_own_things_are_handed_over_as_before(road, source, letter, word):
    assert word in handed(road, letter, source)


@pytest.mark.parametrize(("letter", "an_aunt"), [
    ("ನಾನು ಇದನ್ನು ಓದಿ ಅತ್ತೆ.", False), ("ಇದನ್ನ ಓದಿ ನಾನು ಅತ್ತೆ", False), ("ನಾನೂ ಅತ್ತೆ 😢", False), ("ನಾನು ಅತ್ತೆ😭😭 ನೀವು?", False), ("ನಾನು ತುಂಬಾ ಅತ್ತೆ\nನೀವು?", False), ("ನಾವು ಅತ್ತೆವು ❤️", False),
    ("ನನ್ನ ಅತ್ತೆ ಬಂದರು.", True), ("ಅವರು ನನ್ನ ಅತ್ತೆ.", True), ("ನಾನು ಅತ್ತೆ ಮನೆಯಲ್ಲಿ ಓದಿದೆ.", True), ("ನಾನು ಓದಿದೆ\nಜೊತೆಗೆ ನನ್ನ ಅತ್ತೆ 😊", True), ("ನಾನು, ಅತ್ತೆ, ಮಾವ ಓದಿದ್ವಿ.", True),
])  # fmt: skip
def test_who_writes_that_she_cried_is_not_handed_the_word_for_an_aunt(road, letter, an_aunt):
    """One word is both. A letter ends in a heart or a line break where a voice only stops."""
    assert ("ಅತ್ತೆ = aunt" in handed(road, letter, "kn")) is an_aunt


TOLD, NOT_TOLD = "मैं रोई।", "मुझे रोना आ गया।"


@pytest.fixture
def into_hindi(monkeypatch):
    monkeypatch.setattr("worker.letter.PAIRS", (("en", "hi"),))
    monkeypatch.setattr("worker.letters.words_given", lambda *_: [])


def test_a_letter_in_hindi_that_makes_a_man_or_a_woman_of_the_writer_is_asked_for_once_more_with_that_said(road, into_hindi):
    sarvam = Wire(written(TOLD), written(NOT_TOLD))
    assert road(sarvam, lambda put, desk: put("I cried.", target="hi")) == Put(NOT_TOLD, True, False)
    first, second = (request["messages"] for request in sarvam.asked_to_write)
    assert second[: len(first)] == first and second[len(first)]["content"] == TOLD and "मैं रोई" in second[-1]["content"] and "आऊँगा/आऊँगी" in second[-1]["content"]


def test_where_the_end_of_a_verb_alone_tells_it_nothing_is_asked_again(road, into_hindi):
    """Asked again, a letter of two sentences came back as its second one."""
    sarvam = Wire(written("सिर घूम रहा है, कल पढ़ूँगा।"))
    assert road(sarvam, lambda put, desk: put("I am dizzy, I will read tomorrow.", target="hi")).words == "सिर घूम रहा है, कल पढ़ूँगा/पढ़ूँगी।"
    assert len(sarvam.sent_at) == 1


def test_what_comes_the_second_time_is_the_whole_letter_or_none(road, into_hindi):
    sarvam = Wire(written("सुबह से सिर घूम रहा था, इसलिए मैं सो गया।"), written("आँख लग गई।"))
    assert road(sarvam, lambda put, desk: put("I was dizzy since morning, so I fell asleep.", target="hi")) == FAILED and len(sarvam.sent_at) == 2


def test_and_if_it_still_does_her_own_words_stand(road, into_hindi):
    sarvam = Wire(written(TOLD), written(TOLD), written(NOT_TOLD))
    assert road(sarvam, lambda put, desk: put("I cried.", target="hi")) == FAILED and len(sarvam.sent_at) == 2


def test_whatever_else_is_wrong_with_one_in_hindi_is_asked_again_as_it_was(road, into_hindi):
    sarvam = Wire(written(""), written(NOT_TOLD))
    assert road(sarvam, lambda put, desk: put("I cried.", target="hi")).words == NOT_TOLD
    assert sarvam.asked_to_write[0]["messages"] == sarvam.asked_to_write[1]["messages"]


def test_a_friends_name_with_an_ending_is_handed_over():
    assert letters_module.standing_in(("ನಿಖಿಲ್", "Meera", "Ann", "ಮೀರಾ"), "ನಿಖಿಲ್‌ಗೆ ಹೇಳಿ, Meera's Annual") == ["ನಿಖಿಲ್", "Meera"]
    assert letters_module.standing_in(("ರಾಜ್\u200cಕುಮಾರ್",), "ರಾಜ್\u200cಕುಮಾರ್, ಬಾ!") == ["ರಾಜ್\u200cಕುಮಾರ್"], "one with a joiner in it"


@pytest.mark.parametrize("letters", [1, 500])
def test_there_is_room_for_the_longest_letter_that_the_look_lets_pass(road, letters):
    sarvam, sent = Wire(), "a" * letters
    road(sarvam, lambda put, desk: put(sent))
    longest = "ಅ" * (2 * letters + 40)
    assert sarvam.asked_to_write[0]["max_tokens"] >= len(longest.encode("utf-8")), "a token holds a byte at the least"


def test_after_one_429_it_is_asked_once_more(road):
    sarvam = Wire(refused(429), written(CAME))
    assert road(sarvam) == RIGHT and len(sarvam.sent_at) == 2


@pytest.mark.parametrize("problem", [refused(429), httpx.ConnectError("zibbledorf"), httpx.ConnectTimeout("zibbledorf")])
def test_too_many_or_no_connection_is_no_try(road, problem):
    assert road(Wire(problem, problem)) == NOT_TRIED


def test_and_they_cost_nothing(road, tmp_path):
    road(Wire(refused(429), refused(429)))
    assert rows(tmp_path)[-1]["rupees"] == 0


@pytest.mark.parametrize("problem", [refused(500), refused(400), httpx.ReadError("zibbledorf"), KeyError("zibbledorf")])
def test_whatever_else_goes_wrong_is_a_failed_try_and_never_an_error(road, problem):
    sarvam = Wire(problem)
    assert road(sarvam) == FAILED and len(sarvam.sent_at) == 1


def test_a_language_that_there_is_not_or_her_own_is_a_failed_try_too(road):
    sarvam = Wire()
    assert road(sarvam, lambda put, desk: put(target="xx")) == FAILED and sarvam.sent_at == []
    assert road(sarvam, lambda put, desk: put(target="en")) == FAILED and sarvam.sent_at == []


@pytest.mark.parametrize("pair", [("en", "mr"), ("mr", "kn"), ("te", "en")])
def test_for_a_pair_that_is_not_on_the_list_nothing_is_sent_should_anybody_ask(road, pair):
    sarvam = Wire()
    assert road(sarvam, lambda put, desk: put("x", *pair)) == FAILED and sarvam.sent_at == []


def test_nor_for_one_that_has_examples_and_is_taken_off_the_list(road, monkeypatch):
    monkeypatch.setattr("worker.letter.PAIRS", (("kn", "en"),))
    sarvam = Wire()
    assert road(sarvam) == FAILED and sarvam.sent_at == []


def test_a_silent_request_is_given_up_twenty_seconds_after_it_was_sent(road):
    async def walk(put, desk):
        began = now()
        return await put(), now() - began

    put, seconds = road(Wire((25, written(CAME))), walk)
    assert put == FAILED and seconds == pytest.approx(20, abs=0.1)


def test_one_that_comes_after_nineteen_seconds_is_shown(road):
    assert road(Wire((19, written(CAME)))) == RIGHT


def test_the_twenty_seconds_do_not_run_while_it_waits_for_its_turn(road):
    async def walk(put, desk):
        held = desk.answers._turns.next(5)
        await held.comes(1)
        waiting = asyncio.ensure_future(put())
        await asyncio.sleep(30)
        assert desk.sarvam.sent_at == [], "it stands in the line of the questions in writing"
        held.end()
        return await waiting

    assert road(Wire((19, written(CAME))), walk) == RIGHT


WRONG = {
    "empty": written(""), "cut off": written(CAME[:9], finish="length"), "a name changed": written(WITHOUT_THE_NAME),
    "a name added": written(ONE_MORE), "the task": written(TASK), "the same": written(SENT), "Latin letters": written("Shyam nachikondidda."),
}


@pytest.mark.parametrize("wrong", WRONG.values(), ids=WRONG)
def test_what_did_not_come_right_is_asked_once_more_in_the_same_try(road, wrong):
    sarvam = Wire(wrong, written(CAME))
    assert road(sarvam) == RIGHT and len(sarvam.sent_at) == 2


@pytest.mark.parametrize("wrong", WRONG.values(), ids=WRONG)
def test_and_then_the_try_has_failed(road, wrong):
    sarvam = Wire(wrong, wrong, written(CAME))
    assert road(sarvam) == FAILED and len(sarvam.sent_at) == 2


def test_letters_are_sent_one_a_second_also_while_one_is_under_way(road):
    sarvam = Wire((5, written(CAME)), written(CAME), written(CAME))

    async def walk(put, desk):
        return await asyncio.gather(put(), put(), put())

    assert road(sarvam, walk) == [RIGHT] * 3
    first, second, third = sarvam.sent_at
    assert second - first == pytest.approx(1) and third - second == pytest.approx(1)


@pytest.mark.parametrize("first", [refused(429), written("")])
def test_what_is_asked_once_more_waits_its_second_too(road, first):
    sarvam = Wire(first, written(CAME))
    road(sarvam)
    assert sarvam.sent_at[1] - sarvam.sent_at[0] >= 1


def test_silent_letters_leave_places_for_a_question(road):
    async def walk(put, desk):
        waiting = [asyncio.ensure_future(put()) for _ in range(6)]
        await asyncio.sleep(8)
        assert desk.sarvam.under_way == 2
        turn = desk.answers._turns.next()
        await turn.comes(0.1)
        turn.end()
        for one in waiting:
            one.cancel()
        await asyncio.gather(*waiting, return_exceptions=True)
        assert desk.answers._turns.free == 5, "whoever stops waiting gives the places back"

    road(Wire(*[(25, written(CAME))] * 6), walk)


def test_when_the_money_for_letters_has_ended_nothing_is_sent(road, monkeypatch):
    """The price is made up: 40 paise a request."""
    monkeypatch.setattr("worker.writer.conversations_cost", lambda tokens_in, tokens_out: 0.4)
    sarvam = Wire()
    sarvam.writings = [written(CAME) for _ in range(9)]

    async def walk(put, desk):
        return [await put(), await put(), await put(), await put(payer=Payer("entry-x-own-2", MEERA.club))]

    assert road(sarvam, walk) == [RIGHT, RIGHT, SPENT, RIGHT] and len(sarvam.sent_at) == 3


def test_so_it_is_when_the_clubs_or_everybodys_has(road, monkeypatch):
    """The same made-up price."""
    monkeypatch.setattr("worker.writer.conversations_cost", lambda tokens_in, tokens_out: 0.4)
    for limits in (Limits(rupees_for_letters_a_club=0.3), Limits(rupees_a_day=10.3)):
        assert road(Wire(), limits=limits) == SPENT


def test_a_usual_letter_can_be_paid_with_the_usual_numbers(road):
    """The longest can cost eleven paise at the most: far from a rupee."""
    sarvam = Wire(written("ಅ" * 500))
    assert road(sarvam, lambda put, desk: put("a" * 500)).words


def test_her_words_stand_in_no_log_and_no_ledger(road, tmp_path, caplog):
    caplog.set_level(logging.DEBUG)
    for problem in (written(""), written(ONE_MORE), refused(500), httpx.ReadError(SENT), KeyError(SENT), (25, written(CAME)), written(CAME)):
        road(Wire(problem, problem))
    said = caplog.text + (tmp_path / "ledger.jsonl").read_text()
    assert "a letter did not come right into kn: nothing whole" in said and "KeyError" in said
    assert not any(word in said for word in ("zibbledorf", "Shyam", "ಶ್ಯಾಮ್", "ನಾಚಿಕೊ"))
