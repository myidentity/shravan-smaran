"""The whole way of a question in Hindi, aloud and in writing: what the models are given, what is said, and that nothing which comes later is told on the way."""

import json
import re

import aiohttp
import pytest

from book.about import About, about_at
from book.books import BOOKS, FIRST
from book.names import load_names, names_file
from book.night import lines_in, lines_of_the_book, text_file
from book.reading import WORDS, Night
from tests.made_hindi import opened, with_hindi
from tests.made_night import LAST, LINES, TWO_FIRST
from tests.made_second import two_books_in
from tests.never_told import told_of_another, told_too_early
from tests.stand_in import written
from tests.test_worker_ahead import COMES_LATER, there
from tests.test_words_alone import words_of
from tests.worker_made_up_sarvam import SILENCE, made_up, until  # noqa: F401 (made_up is a fixture)
from tests.worker_stand_ins import ANNA, Sarvam, club_in, looks, notebook_of, play, press, proof, purse_in, same, stands_on
from worker import ear, voice
from worker.into_language import names_in_it
from worker.judge import Judge
from worker.of_a_book import from_english, takes_for_ours
from worker.echo_guard import what_is_hers
from worker.told import told_to
from worker.writer import can_be_spoken, without_sentence

HI = words_of("hi")["svaram"]
FIXED = {name: text for name, text in HI.items() if isinstance(text, str) and name != "language"}
KEYS = pytest.mark.parametrize("key", list(BOOKS))
ENGLISH, HINDI = "Shyam hid it under the mat.", "श्याम ने उसे चटाई के नीचे छिपा दिया।"


@pytest.fixture
def ask(tmp_path, made_night):
    """One question in Hindi, aloud or in writing; gives the judge's Answer."""
    db = club_in(tmp_path)

    def one(sarvam, question="वह कहाँ है?", way="ear", line=7, ahead=False, only_the_book_in=(), language="hi"):
        notebook = notebook_of(db, ANNA)
        judge = Judge(sarvam, purse_in(tmp_path), made_night, notebook, only_the_book_in)
        pressed = notebook.ask(press(db, ANNA, line=line, language=language, way=way))

        async def walk():
            answer = await judge.answer(pressed, question, ahead=ahead)
            await judge.at_rest()
            return answer

        return play(walk())

    return one


# What is said


def test_every_sentence_of_svarams_is_hindi_and_nobodys_mother_is_ours_in_it():
    for name, text in FIXED.items():
        assert can_be_spoken(text.format(night="पड़ाव दो", book="गोदान"), "hi"), name
        assert text.endswith(("।", "?", ":")) and " ।" not in text, name
        assert all(takes_for_ours(text, "hi", book) is None for book in BOOKS.values()), name


@KEYS
def test_none_of_them_is_taken_for_a_word_about_the_book(key):
    about = About(BOOKS[key].folder, WORDS).of_the_book(key).with_nights(2, 1)
    assert [name for name, text in FIXED.items() if name not in ("held_in", "on_the_shelf") and about.is_spoken_of(text, "hi")] == []


def test_the_fixed_sentence_is_found_behind_an_answer_with_its_own_full_stop():
    said = HI["not_told"]
    assert without_sentence(f"श्याम रोया। {said}", said) == "श्याम रोया।" and without_sentence(said, said) == "" == without_sentence(said.replace("।", "."), said)
    assert without_sentence(f"श्याम रोया। {said} माँ ने पूछा।", said) == "श्याम रोया। माँ ने पूछा।"


def test_aloud_it_is_written_in_hindi_from_the_lines_in_hindi(ask):
    sarvam = Sarvam(checks=[looks()], writings=[written(HINDI)])
    assert ask(sarvam).text == HINDI
    [request] = sarvam.asked_to_write
    assert "Answer in Hindi, every word in its own script" in request["messages"][0]["content"] and LINES["hi"][5] in request["messages"][0]["content"] and LINES["hi"][8] not in request["messages"][0]["content"]


def test_aloud_an_answer_that_says_my_mother_is_written_once_more(ask):
    sarvam = Sarvam(checks=[looks()], writings=[written("मेरी माँ बीमार थी।"), written("श्याम की माँ बीमार थी।")])
    assert ask(sarvam).text == "श्याम की माँ बीमार थी।"
    assert 'You wrote "मेरी माँ"' in sarvam.asked_to_write[1]["messages"][-1]["content"] and "in Hindi" in sarvam.asked_to_write[1]["messages"][-1]["content"]


def test_in_writing_it_is_proved_in_english_and_put_into_hindi_with_the_books_line(ask):
    sarvam = Sarvam(checks=[looks(), proof(), same()], writings=[written(ENGLISH), written(HINDI)])
    answer = ask(sarvam, way="eye")
    assert (answer.kind, answer.text, answer.proved) == ("answer", HINDI, ENGLISH)
    told = sarvam.asked_to_write[1]["messages"]
    assert "from English into Hindi" in told[0]["content"] and "Shyam = श्याम" in told[0]["content"] and told[1:3] == [{"role": "user", "content": HI["from_english"]["examples"][0][0]}, {"role": "assistant", "content": HI["from_english"]["examples"][0][1]}]


def test_in_one_book_alone_the_book_may_answer_with_its_own_line_and_in_the_others_as_before(ask):
    """A name that a model changes in one book's answers takes nothing from the others, nor from whoever reads that book in another language."""

    def told(only, language="hi", way="eye"):
        answer = ask(Sarvam(checks=[looks(), proof()], writings=[written(ENGLISH), written(HINDI)]), way=way, only_the_book_in=only, language=language)
        return answer.kind, answer.text, answer.rests_on and answer.rests_on.line

    assert told(("hi:shyamchi_aai",)) == told(("hi",)) == ("line", "", 5)
    assert told(("hi:koti_chennaya",)) == told(("kn:shyamchi_aai",)) == told(()) == ("answer", HINDI, None)
    assert told(("hi:shyamchi_aai",), language="en") == ("answer", ENGLISH, None)


@pytest.mark.parametrize("wrong", ["वह उसे चटाई के नीचे छिपाता है।", "श्याम ने मेरी माँ की चटाई के नीचे छिपाया।", "Shyam ने उसे छिपाया।", "ಶ್ಯಾಮ್ ಬಚ್ಚಿಟ್ಟ.", "उत्तर: श्याम ने उसे छिपाया।"])
def test_one_that_does_not_come_right_is_tried_once_more(ask, wrong):
    assert ask(Sarvam(checks=[looks(), proof(), same()], writings=[written(ENGLISH), written(wrong), written(HINDI)]), way="eye").text == HINDI


@pytest.mark.parametrize("way", ["ear", "eye"])
@pytest.mark.parametrize("question", ["क्या कुआँ भर जाता है?", "Kya kuan bhar jata hai?"])
def test_whoever_asks_for_what_comes_later_is_told_where_and_nothing_else(ask, way, question):
    def told(*checks):
        answer = ask(Sarvam(checks=[COMES_LATER, *checks]), question, way=way, ahead=True)
        return answer.kind, answer.text, answer.tells_at

    assert told(stands_on({LAST: 0.9}), there(0.95)) == ("held", HI["held_here"], LAST)
    assert told(stands_on({TWO_FIRST: 0.9}), there(0.95)) == ("held", HI["held_in"].format(night="पड़ाव दो"), TWO_FIRST)
    assert told(stands_on({5: 0.01}, none=0.99)) == ("held", HI["held_nowhere"], None)


def test_a_book_of_the_shelf_that_is_not_here_is_said_not_to_be():
    """The words are the app's own, and the look at what an answer promises or denies does not take them for either."""
    about = about_at(Night(), 300)
    said = about.instead("क्या गोदान यहाँ पढ़ी जा सकती है?", "hi")
    assert said == HI["on_the_shelf"].format(book="गोदान") and not about.is_wrong_about_the_shelf("क्या गोदान यहाँ पढ़ी जा सकती है?", said)


def test_what_is_not_in_hindi_yet_is_no_place_that_a_reader_of_hindi_is_sent_to(tmp_path):
    """Milestone Two stands here in English and Kannada: "the book tells it in Milestone Two" is true for these two readers, and for one of Hindi there is no such milestone, on the sheet either."""
    book, words = (made := two_books_in(tmp_path)), with_hindi(tmp_path, made)
    text_file("hi", folder=book.folder, night=2).unlink()
    night, db = opened(book, words), club_in(tmp_path)

    def told(language):
        notebook = notebook_of(db, ANNA)
        judge = Judge(Sarvam(checks=[COMES_LATER, stands_on({TWO_FIRST: 0.9}), there(0.95)]), purse_in(tmp_path), night, notebook)
        pressed = notebook.ask(press(db, ANNA, language=language))
        answer = play(judge.answer(pressed, "?", ahead=True))
        return answer.text, judge._told(pressed, "?").about

    said, sheet = told("en")
    assert said.endswith("The book tells it in Milestone Two.") and "Milestone One and Milestone Two" in sheet
    said, sheet = told("hi")
    assert said == json.loads((words / "hi.json").read_text(encoding="utf-8"))["svaram"]["held_nowhere"] and "Milestone Two is not here yet" in sheet


# What the models are given


@KEYS
def test_nothing_that_is_told_later_stands_on_the_sheet_with_the_names_in_hindi(key):
    for begun in (1, 2):
        sheet = About(BOOKS[key].folder, WORDS).of_the_book(key, BOOKS[key].goes_on).with_nights(2, begun).text(("en", "hi"))
        first = min(lines_of_the_book("en", book=BOOKS[key]))
        assert told_too_early(sheet, first - 1) == [] and "In Hindi the book is called “" in sheet and "{" not in sheet
        if key != FIRST.key:
            assert told_of_another(sheet, first) == []


@KEYS
def test_the_tables_for_hindi_tell_nothing_too_early(key):
    given = from_english(HI, BOOKS[key])
    first = min(lines_of_the_book("en", book=BOOKS[key]))
    examples = " ".join(english for english, _ in given["examples"])
    assert told_too_early(examples, first + 60) == [] and all(len(row) == 3 for row in [*given["words"], *given["of_the_book"]])
    same_rows = from_english(words_of("kn")["svaram"], BOOKS[key])
    assert not {row[0] for row in same_rows["words"]} - {row[0] for row in given["words"]}, "a word that Kannada is given is one that a model had put into another"


@KEYS
def test_the_examples_are_right_by_their_own_check(key):
    from worker.into_language import _fault_of

    given = from_english(HI, BOOKS[key])
    assert [(english, hindi) for english, hindi in given["examples"] if _fault_of(hindi, english, "hi", given, BOOKS[key])] == []


@pytest.mark.parametrize("way", ["ear", "eye"])
def test_a_question_in_hindi_is_given_no_more_beside_the_lines_than_one_in_kannada(tmp_path, made_night, way):
    """By that a question is reckoned before it is asked: `BESIDE_THE_LINES` in `worker/spending.py`."""
    notebook = notebook_of(club_in(tmp_path), ANNA)

    def beside(language, question):
        pressed = notebook.ask(press(notebook._db, ANNA, language=language, way=way))
        given = "".join(message["content"] for message in told_to(pressed, question, made_night, notebook).to_write)
        for line in made_night.up_to(pressed.line, language).values():
            given = given.replace(line, "")
        return given

    hindi = beside("hi", "आपके पास कौन सी किताबें हैं?")
    assert "“गोदान” by प्रेमचंद" in hindi and len(hindi.encode()) <= len(beside("kn", "ಯಾವ ಪುಸ್ತಕಗಳಿವೆ?").encode())


# Its ear and its voice


async def test_the_ear_listens_for_hindi_with_the_names_in_hindi(made_up, tmp_path):  # noqa: F811
    told = []
    names = [name.spelled["hi"] for name in load_names(names_file(FIRST))][:3]
    hearing = ear.Ear(lambda: ear.Listening("hi", names), purse_in(tmp_path), type("Hearer", (), {"__getattr__": lambda self, name: lambda *words: told.append(name)})())
    for _ in range(20):
        hearing.push(SILENCE)
    await until(lambda: "ear_open" in told)
    assert made_up.asked["language-code"] == "hi-IN" and json.loads(made_up.asked["keyterms"]) == names == ["श्याम", "बयो", "आवडी"]
    await hearing.close()


def test_svarams_own_words_that_come_back_through_the_microphone_are_not_hers():
    said = "श्याम की माँ को मलेरिया था। माँ रोज़ थक जाती थी।"
    assert what_is_hers("श्याम की मां को मलेरिया था", said) == "" and what_is_hers("श्याम की मां को मलेरिया था वह क्यों रोया", said) == "वह क्यों रोया"
    assert what_is_hers("वह क्यों रोया?", said) == "वह क्यों रोया?"


async def test_the_voice_speaks_hindi_in_svarams_own_voice(made_up):  # noqa: F811
    async with aiohttp.ClientSession() as http:
        synthesis = voice.SarvamVoice(http)
        assert [frame async for frame in synthesis("कहानी अभी वहाँ तक नहीं पहुँची है।", "hi")]
        await synthesis.close()
    assert [made_up.config[name] for name in ("speaker", "target_language_code")] == ["aparna_en_companion", "hi-IN"]


def test_a_name_of_the_shelf_is_no_name_of_the_story():
    from book.shelf import load_shelf

    for book in load_shelf().books[1:]:
        for text in (f"“{book.name['hi']}” यहाँ है।", f"यह {book.writer['hi']} ने लिखी।"):
            assert names_in_it(text, "hi", FIRST) == [], text


@KEYS
def test_the_words_of_the_book_are_given_as_its_hindi_text_has_them(key):
    """Of those that stand in its English lines where these have Hindi beside them: some lines are read to nobody, and a milestone may have no Hindi yet."""
    book = BOOKS[key]
    there = [number for number in book.nights if text_file("hi", folder=book.folder, night=number).exists()]
    hindi = {number: line for night in there for number, line in lines_in("hi", night=night, book=book).items()}
    heard = " ".join(line for number, line in lines_of_the_book("en", book=book).items() if number in hindi)
    hindi = " ".join(hindi.values())
    rows = [(word, found) for word, _, found in from_english(HI, book)["words"] if word != "traveller" and re.search(rf"\b{word}", heard, re.IGNORECASE)]  # so the app calls the one whom the book gives no name
    assert len(rows) >= 5 and [word for word, found in rows if not re.search(rf"(?<![\u0900-\u097f])(?:{found})", hindi)] == []
