"""Asked in Hindi: which questions and which answers are about the book as a book, about a milestone that is not begun, or about the other books of the shelf, and which are about the story."""

import pytest

from book.about import About, about_at
from book.books import BOOKS, FIRST
from book.night import lines_of_the_book
from book.other_books import asks_for_books, denies, named_in, promises
from book.reading import WORDS
from tests.both_nights import the_book_of

STONES, KOTI = "hungry_stones", "koti_chennaya"


@pytest.fixture(scope="module")
def both(tmp_path_factory):
    return the_book_of(2, tmp_path_factory.mktemp("both"))


def about(key):
    return About(BOOKS[key].folder, WORDS).of_the_book(key).with_nights(2, 1)


OF_THE_BOOK = {
    FIRST.key: [
        "यह किताब किसने लिखी?", "इस किताब को किसने लिखा है?", "यह किताब कब लिखी गई थी?", "किताब के नाम का क्या मतलब है?", "पूरी किताब में कितनी रातें हैं?", "इसमें कितने पड़ाव हैं?", "क्या इस किताब पर कोई फिल्म बनी है?", "आप कौन हैं?",
        "आपका नाम क्या है?", "मैं यहाँ क्या कर सकता हूँ?", "यहां क्या-क्या किया जा सकता है?", "यह ऐप क्या है?", "इसके लेखक कौन हैं?", "साने गुरुजी कौन थे?", "अपने बारे में कुछ बताइए।", "श्यामची आई किसने लिखी?", "क्या इसका अनुवाद हुआ है? किताब का अनुवाद किसने किया?",
        "श्याम की माँ किसने लिखी?",
    ],
    STONES: ["यह कहानी किसने लिखी? रवीन्द्रनाथ ने?", "क्षुधित पाषाण कब छपी?", "रवींद्रनाथ टैगोर कौन थे?", "क्या गुलज़ार ने इस पर फ़िल्म बनाई?", "इसमें कितने पड़ाव हैं?"],
    KOTI: ["कोटि चेन्नय क्या है?", "कोटि चेन्नय किताब किस भाषा में लिखी गई?", "कोटि चेन्नय के बारे में बताइए।", "कोटि-चेन्नय पर कौन सी फ़िल्म बनी?", "पंजे मंगेश राव कौन थे?"],
}  # fmt: skip
OF_THE_STORY = {
    FIRST.key: [
        "श्याम की माँ को क्या बीमारी है?", "श्याम क्यों रोया?", "पेड़ के कितने चक्कर लगाने हैं?", "माँ उससे क्या करने को कहती है?", "बयो कौन है?", "श्याम को किसने बुलाया?", "किताब में माँ क्या कहती है?", "श्याम अपने बारे में क्या कहता है?",
        "माँ कौन सी किताब पढ़ने को कहती है?", "वहाँ क्या हो रहा है?", "श्याम क्या कर सकता है?", "Shyam ki maa kyun roti hai?", "Usko kya bimari hai?", "व्रत क्या होता है?", "रात को कौन आया?", "रात 2 बजे कौन आया?", "वह दो रात वहाँ रुका?", "श्याम को आप कौन सी सज़ा देते?",
    ],
    STONES: ["दूसरी रात क्या हुआ?", "महल किसने बनवाया?", "मुंशी ने उसे क्या चेतावनी दी?", "उसने रिपोर्ट क्यों नहीं लिखी?", "नौकर रात को क्यों नहीं रुकते?"],
    KOTI: ["कोटि और चेन्नय को किसने पाला?", "कोटि चेन्नय की माँ का नाम क्या है?", "कोटि चेन्नय के बैलों को किसने मारा?", "मंत्री ने क्या कहा?", "देयी कौन है?"],
}  # fmt: skip


@pytest.mark.parametrize(("key", "question"), [(key, one) for key, some in OF_THE_BOOK.items() for one in some])
def test_a_question_about_the_book_goes_to_its_sheet(key, question):
    assert about(key).is_asked_of(question)


@pytest.mark.parametrize(("key", "question"), [(key, one) for key, some in OF_THE_STORY.items() for one in some])
def test_a_question_about_the_story_goes_to_its_lines(key, question):
    assert not about(key).is_asked_of(question)


@pytest.mark.parametrize(
    ("key", "text", "is_it"),
    [
        (FIRST.key, "इसे साने गुरुजी ने लिखा।", True), (FIRST.key, "इस किताब पर एक फिल्म बनी थी।", True), (FIRST.key, "किताब के लेखक एक शिक्षक थे।", True), (FIRST.key, "किताब में लिखा है कि श्याम की माँ को मलेरिया था।", False),
        (FIRST.key, "श्याम की माँ को मलेरिया है।", False), (FIRST.key, "भक्तिविजय संतों की कथाओं की किताब है।", False), (FIRST.key, "उसने अपनी स्लेट पर लिखा।", False), (STONES, "यह रवीन्द्रनाथ ठाकुर की कहानी है।", True),
        (STONES, "अजनबी उस महल में अकेला रहता है।", False), (KOTI, "कोटि चेन्नय कहानी 1924 में छपी।", True), (KOTI, "कोटि और चेन्नय देयी के जुड़वाँ बेटे हैं।", False),
    ],
)  # fmt: skip
def test_whether_an_answer_speaks_of_the_book_itself(key, text, is_it):
    assert about(key).is_spoken_of(text, "hi") == is_it


OF_TWO = ["पड़ाव दो में क्या होता है?", "क्या पड़ाव 2 यहाँ है?", "दूसरा पड़ाव क्या है?", "दूसरे पड़ाव में क्या है?", "दूसरी रात में क्या होता है?", "2रे पड़ाव में क्या है?"]
OF_THREE = ["क्या पड़ाव तीन है?", "तीसरा पड़ाव कब आएगा?", "क्या तीसरी रात भी है?", "पड़ाव 3 में क्या है?"]


@pytest.mark.parametrize("question", OF_TWO)
def test_whoever_has_begun_milestone_two_asks_the_lines_about_it_and_everybody_else_the_sheet(both, question):
    assert about_at(both, 281).is_asked_of(question) and about_at(both, 354).is_asked_of(question)
    assert not about_at(both, 355).is_asked_of(question) and not about_at(both, 463).is_asked_of(question)


@pytest.mark.parametrize("question", OF_THREE)
def test_a_question_about_the_third_goes_to_the_sheet_whoever_asks(both, question):
    assert all(about_at(both, line).is_asked_of(question) for line in (281, 354, 355, 463))


@pytest.mark.parametrize(("text", "from_night"), [("पड़ाव दो में उसकी बहन की शादी है।", 2), ("दूसरे पड़ाव में एक नाव है।", 2), ("यह तीसरी रात की बात है।", 3), ("पड़ाव तीन में फूल हैं।", 3), ("रात दो बजे चोर आए।", 99), ("यह पड़ाव एक में है।", 99), ("वे दो रात जागे।", 99)])
def test_an_answer_that_names_a_milestone_which_she_has_not_begun_must_stand_on_the_sheet(both, text, from_night):
    assert about_at(both, 354).is_spoken_of(text, "hi") == (from_night < 99)
    assert about_at(both, 355).is_spoken_of(text, "hi") == (from_night == 3)


# The other books of the shelf


@pytest.mark.parametrize(
    "question",
    [
        "आपके पास कौन सी किताबें हैं?", "यहाँ कौन-कौन सी किताबें हैं?", "कितनी किताबें हैं?", "क्या कोई और किताब है?", "शेल्फ़ पर क्या है?", "शेल्फ पर और क्या है?", "और किताबें दिखाइए।", "क्या मैं यहाँ गोदान पढ़ सकता हूँ?", "क्या मेघदूत यहां सुनी जा सकती है?",
        "क्या दूसरी किताबें भी हैं?",
    ],
)  # fmt: skip
def test_a_question_for_other_books_is_known(question):
    assert asks_for_books(question)


@pytest.mark.parametrize("question", ["माँ कौन सी किताब पढ़ती है?", "श्याम कौन सी बुरी किताबें पढ़ता है?", "क्या मैं यहाँ पड़ाव दो सुन सकता हूँ?", "माँ के पास कौन है?", "श्याम कौन सी किताबें पढ़ता है?", "यहाँ से वह कहाँ गया?", "भूखे लोग कहाँ हैं?"])
def test_a_question_of_the_story_is_none(question):
    assert not asks_for_books(question)


GODAAN = "Can I read Godaan here?"


@pytest.mark.parametrize(("text", "says_so"), [("Godaan यहाँ पढ़ी जा सकती है।", True), ("हाँ, Godaan यहाँ है।", True), ("Godaan जल्द ही आएगी।", True), ("Godaan अभी यहाँ नहीं है।", False), ("Godaan कब आएगी, यह किसी को नहीं पता।", False), ("Godaan शेल्फ़ पर है। अभी वह नहीं पढ़ी जा सकती।", False)])
def test_an_answer_that_promises_a_book_which_is_not_here_is_caught(text, says_so):
    assert promises(GODAAN, text, ["श्याम की माँ"]) == says_so


@pytest.mark.parametrize(
    ("text", "says_so"),
    [
        ("The Hungry Stones अभी यहाँ नहीं पढ़ी जा सकती।", True), ("The Hungry Stones अभी यहाँ नहीं है।", True), ("The Hungry Stones कब आएगी, किसी को नहीं पता।", True), ("The Hungry Stones यहाँ पढ़ी और सुनी जा सकती है।", False),
        ("The Hungry Stones यहाँ है। बाक़ी किताबें अभी यहाँ नहीं हैं।", False), ("The Hungry Stones का तीसरा पड़ाव अभी यहाँ नहीं है।", False),
    ],
)  # fmt: skip
def test_an_answer_that_denies_a_book_which_is_here_is_caught(text, says_so):
    assert denies("Is The Hungry Stones here?", text, {FIRST.key, STONES}) == says_so


def test_no_line_of_a_book_is_taken_for_a_word_about_the_book():
    """The lines in Marathi too: they stand in the same letters, and nobody asks or answers in them here."""
    for key, book in BOOKS.items():
        for language in ("hi", "mr"):
            lines = lines_of_the_book(language, book=book) if (book.folder / f"night-01.{language}.tsv").exists() else {}
            here = about(key).with_nights(2, 2)
            assert [n for n, line in lines.items() if here.is_spoken_of(line, "hi")] == [], (key, language)


def test_no_name_of_the_shelf_is_found_in_a_line():
    for book in BOOKS.values():
        path = book.folder / "night-01.hi.tsv"
        if path.exists():
            assert [n for n, line in lines_of_the_book("hi", book=book).items() if named_in(line, book.key)] == []
