"""A book that in one language answers with its own line and nothing that a model wrote (`--only-the-book-in hi:hungry_stones`): in writing, and on the cards of what somebody asked, also where the answer was written
before the option was set. In every other book and language an answer and its card are what they were. The three cards of a milestone are part of the book, and stay."""

import asyncio

import pytest

from server.limits import Limits
from tests.made_hindi import opened, with_hindi
from tests.made_night import LAST, LINES
from tests.made_second import SECOND_CARDS, SECOND_LAST, SECOND_LINES, two_books_in
from tests.phone import words_in
from tests.server_cards import MadeCards, again, asked, stored_question
from tests.stand_in import written
from tests.test_cards_own import own, the_next_day
from tests.test_worker_written import NOW, Desk
from tests.worker_stand_ins import ANNA, Sarvam, looks, play, proof, same, stands_on
from worker.smaran.own import read_aloud

FIRST_BOOK, SECOND = "shyamchi_aai", "hungry_stones"
ONLY = f"hi:{SECOND}"
IN_ENGLISH, TOLD = "He lived alone by the river.", {"en": "He lived alone by the river.", "kn": "ಅವನು ನದಿಯ ಬಳಿ ಒಬ್ಬನೇ ಇದ್ದ.", "hi": "वह नदी के पास अकेला रहता था।"}
QUESTION = {"en": "Where did he live?", "kn": "ಅವನು ಎಲ್ಲಿ ಇದ್ದ?", "hi": "वह कहाँ रहता था?"}
LINE = {FIRST_BOOK: 5, SECOND: 10002}
AT = {FIRST_BOOK: LAST, SECOND: SECOND_LAST}
LINES_OF = {FIRST_BOOK: LINES, SECOND: SECOND_LINES}
OTHERS = pytest.mark.parametrize(("language", "book"), [("en", SECOND), ("kn", SECOND), ("en", FIRST_BOOK), ("kn", FIRST_BOOK), ("hi", FIRST_BOOK)])
FIXED = [text for text in words_in("hi")["svaram"].values() if isinstance(text, str)]


@pytest.fixture(scope="module")
def books(tmp_path_factory):
    folder = tmp_path_factory.mktemp("books")
    book = two_books_in(folder)
    return opened(book, with_hindi(folder, book))


@pytest.fixture
def run(tmp_path, books):
    """run(walk, sarvam): the answers in writing of a server that was started with the option."""

    def run(walk, sarvam):
        desk = Desk(tmp_path, books, sarvam=sarvam, limits=Limits(only_the_book_in=ONLY))

        async def whole():
            await walk(desk)
            await asyncio.sleep(60)
            await desk.answers.close()

        play(whole())
        return desk

    return run


def answers(language, book):
    """A Sarvam that writes a right answer, and finds the line under it."""
    into = [] if language == "en" else [written(TOLD[language])]
    return Sarvam(checks=[looks(), proof(), *([same()] if into else []), stands_on({LINE[book]: 0.9})], writings=[written(IN_ENGLISH), *into])


def asks(run, language, book, sarvam):
    async def walk(desk):
        desk.take(desk.press(language=language, line=AT[book]), QUESTION[language])

    desk = run(walk, sarvam)
    (message,) = desk.messages
    return message, desk


# In writing


def test_in_that_book_and_language_the_whole_answer_is_the_books_own_line(run):
    message, desk = asks(run, "hi", SECOND, Sarvam(checks=[looks(), proof(), stands_on({10002: 0.9})], writings=[written(IN_ENGLISH), written(TOLD["hi"])]))
    assert message == {"t": "written", "kind": "line", "text": "", "book": SECOND_LINES["hi"][10002], "sound": None}
    assert len(desk.sarvam.asked_to_write) == 1, "no model is even asked to put its answer into Hindi"


@pytest.mark.parametrize("checks", [
    [looks(told=0.1, about="world"), stands_on({10002: 0.01}, none=0.99)], [looks(), proof(tells=0.1), stands_on({10002: 0.01}, none=0.99)], [looks(itself=0.9), proof()],
], ids=["what a word means", "more than the lines tell", "about the book itself"])  # fmt: skip
def test_where_no_line_answers_one_of_svarams_own_sentences_stands_there_and_no_word_of_a_model(run, checks):
    message, _ = asks(run, "hi", SECOND, Sarvam(checks=checks, writings=[written("A yellow metal. It shines."), written("एक पीली धातु।")] * 2))
    assert message["text"] in FIXED and message["book"] is None and message["sound"] is None


@OTHERS
def test_in_every_other_book_and_language_the_answer_is_in_words_with_the_line_under_it(run, language, book):
    message, _ = asks(run, language, book, answers(language, book))
    assert (message["kind"], message["text"], message["book"]) == ("answer", TOLD[language], LINES_OF[book][language][LINE[book]])


# The cards of what was asked


@pytest.fixture
def made(tmp_path, books):
    """made(option, language): somebody with cards on a server that was started so."""

    def make(option, language="hi"):
        made = MadeCards(tmp_path, books, only_the_book=Limits(only_the_book_in=option).only_the_book())
        made.her = made.somebody(language)
        return made

    return make


def _asks(made, language, book, **about):
    return made.ask(QUESTION[language], **{"answer": TOLD[language], "line": LINE[book], "at": AT[book]} | about)


@pytest.mark.parametrize("aloud", [False, True])
def test_the_card_of_an_answer_from_before_the_option_shows_the_books_line_alone_and_says_no_more_aloud(made, aloud):
    made = made(ONLY)
    number = _asks(made, "hi", SECOND, way="ear" if aloud else "eye")
    if aloud:
        again(made.store.db, number, again="answer", again_text=TOLD["hi"], again_line=10002)
    made.finish()
    the_next_day(made)
    (card,) = own(made)
    assert (card["question"], card["answer"], card["quote"]) == (QUESTION["hi"], "", SECOND_LINES["hi"][10002])
    word = card["sounds"]["back"].split("/")[2]
    assert read_aloud(made.store.db, made.night, word, "back", (ONLY,)) == (made.her, SECOND_LINES["hi"][10002], "hi")


def test_where_no_line_stood_under_it_there_is_no_card(made):
    made = made(ONLY)
    _asks(made, "hi", SECOND, line=None)
    made.finish()
    the_next_day(made)
    assert own(made) == []


def test_one_that_was_given_already_goes_when_the_server_is_started_anew_with_the_option(made):
    made = made("")
    _asks(made, "hi", SECOND, line=None)
    made.finish()
    the_next_day(made)
    assert [card["answer"] for card in own(made)] == [TOLD["hi"]]
    made.only_the_book = (ONLY,)
    made.again()
    made.cards.look(made.her)
    assert own(made) == [] and made.shown()["finished"]


@pytest.mark.parametrize("line", [10002, None])
def test_when_the_option_is_taken_off_again_the_card_has_the_words_of_its_answer_as_before(made, line):
    """What is not shown is not deleted: the store holds every answer as it was written."""
    made = made(ONLY)
    number = _asks(made, "hi", SECOND, line=line)
    before = vars(stored_question(made.store.db, number))
    made.finish()
    the_next_day(made)
    assert [card["answer"] for card in own(made)] == ([""] if line else [])
    after = vars(stored_question(made.store.db, number))
    assert {name: value for name, value in after.items() if name != "card_word"} == {name: value for name, value in before.items() if name != "card_word"}
    made.only_the_book = ()
    made.again()
    made.cards.look(made.her)
    made.days_pass(1)
    made.cards.look(made.her)
    assert [(card["answer"], card["quote"]) for card in own(made)] == [(TOLD["hi"], SECOND_LINES["hi"][line] if line else None)]


@OTHERS
def test_in_every_other_book_and_language_a_card_has_its_answer(made, language, book):
    made = made(ONLY, language)
    _asks(made, language, book)
    made.finish()
    the_next_day(made)
    (card,) = own(made)
    assert (card["answer"], card["quote"]) == (TOLD[language], LINES_OF[book][language][LINE[book]])
    word = card["sounds"]["back"].split("/")[2]
    assert read_aloud(made.store.db, made.night, word, "back", (ONLY,))[1].startswith(TOLD[language])


def test_the_three_cards_of_its_milestone_are_part_of_the_book_and_stay(made):
    made = made(ONLY)
    with made.store.change():
        made.cards.places.write(made.her, SECOND_LAST, SECOND_LAST)
    made.cards.look(made.her)
    assert [card["title"] for card in made.shown()["cards"]] == [card["title"]["hi"] for card in SECOND_CARDS]


def test_what_was_answered_aloud_is_asked_again_for_its_card_and_only_the_line_is_kept(run):
    async def walk(desk):
        desk.number = asked(desk.db, ANNA, QUESTION["hi"], NOW, way="ear", language="hi", at=SECOND_LAST, answer="कुछ और।")
        desk.answers.ask_again(ANNA, [desk.number], lambda: None)

    desk = run(walk, Sarvam(checks=[looks(), proof(), stands_on({10002: 0.9})], writings=[written(IN_ENGLISH), written(TOLD["hi"])]))
    row = stored_question(desk.db, desk.number)
    assert (row.again, row.again_text, row.again_line) == ("line", "", 10002)


@pytest.mark.parametrize(("line", "said"), [(10002, [(SECOND_LINES["hi"][10002], "hi")]), (None, [])])
def test_a_card_is_read_aloud_by_the_server_without_the_words_of_the_model(run, line, said):
    """The word of a card's sound that a page still holds from before the option was set. Where no line stood under it there is no sound: nothing is sent to be spoken."""
    heard = []

    async def walk(desk):
        number = asked(desk.db, ANNA, QUESTION["hi"], NOW, language="hi", at=SECOND_LAST, answer=TOLD["hi"], line=line)
        desk.db.execute("UPDATE questions SET card_word = 'a-word' WHERE number = ?", (number,))

        async def sound(word, text, language, purse):
            heard.append((text, language))

        desk.answers._sounds.sound = sound
        await desk.answers.sound("a-word/back")

    run(walk, Sarvam())
    assert heard == said
