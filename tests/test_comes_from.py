"""Where the third book comes from: what its row of the shelf says of it, held against the tables and the papers that stand for it; that a page is told it of this book alone; and that a page is told of its
pictures alone that they are the printed page."""

import json
import re

import pytest

from book.books import BOOKS
from book.shelf import SHELF, load_shelf
from tests.made_night import night_in
from tests.made_second import second_in
from tests.made_third import KEY, third_in, together
from tests.server_web import running

BOOK = BOOKS[KEY]
ITS = next(book for book in load_shelf().books if book.id == KEY).comes_from
README, CREDITS = (BOOK.folder / "README.md").read_text(encoding="utf-8"), (SHELF.parent.parent / "CREDITS.md").read_text(encoding="utf-8")
PAGE = SHELF.parent.parent / "page"
CODES = pytest.mark.parametrize("code", ["en", "kn"])
TEXTS = pytest.mark.parametrize("code", ["en", "kn", "hi"])


def whole(code):
    return " ".join([ITS[code]["short"], *ITS[code]["says"]])


def put_right():
    """In so many places, in every milestone that was cut from the scan."""
    return sum(len(json.loads(path.read_text(encoding="utf-8"))["put_right"]) for path in BOOK.folder.glob("night-*.scan.json"))


@TEXTS
def test_the_number_of_places_is_that_of_the_tables_and_of_every_paper(code):
    assert put_right() == 26 and re.findall(r"\d+", whole(code).replace("1924", "")) == [str(put_right())]
    assert f"put right in the {put_right()} places named below" in README and f"put right in {put_right()} places" in CREDITS


def test_it_says_what_the_papers_stand_for():
    for said in ("1924", "Balasahitya Mandala", "Internet Archive", "Osmania University Digital Library", "Sarvam’s Document AI"):
        assert said in whole("en") and said.replace("’", "'") in CREDITS, said
    for said in ("1924", "ಬಾಲಸಾಹಿತ್ಯ ಮಂಡಲ", "ಇಂಟರ್ನೆಟ್ ಆರ್ಕೈವ್", "ಉಸ್ಮಾನಿಯಾ ವಿಶ್ವವಿದ್ಯಾಲಯ", "ಸರ್ವಂ"):
        assert said in whole("kn"), said
    assert "translation" in whole("en") and "No reader of Kannada has checked either" in whole("en") and "No reader of Kannada has checked the Kannada or the English" in README
    assert "ಪರಿಶೀಲಿಸಿಲ್ಲ" in whole("kn")
    for said in ("1924", "बालसाहित्य मंडल", "इंटरनेट आर्काइव", "उस्मानिया विश्वविद्यालय", "सर्वम"):
        assert said in whole("hi"), said
    assert "अनुवाद एआई ने किया है" in whole("hi") and "किसी ने भी इसे नहीं जाँचा है" in whole("hi")


@TEXTS
def test_it_is_short_in_one_language_and_promises_nothing(code):
    assert len(ITS[code]["short"]) <= 40 and len(ITS[code]["says"]) <= 4 and all(len(one) <= 120 for one in ITS[code]["says"])
    assert not re.search({"en": "[\u0c80-\u0cff\u0900-\u097f]", "kn": "[A-Za-z\u0904-\u0963]", "hi": "[A-Za-z\u0c80-\u0cff]"}[code], whole(code))
    assert not re.search(r"\b(soon|yet|lock\w*|unlock\w*|progress|chapter)\b|ಇನ್ನೂ|ಶೀಘ್ರ|ಅಧ್ಯಾಯ|अभी|जल्द|अध्याय", whole(code), re.IGNORECASE)


def test_no_other_book_has_such_words_and_no_file_of_the_page_has_these():
    assert [book.id for book in load_shelf().books if book.comes_from] == [KEY]
    names = re.compile("1924|Balasahitya|Osmania|Internet Archive|Document AI|ಬಾಲಸಾಹಿತ್ಯ|ಉಸ್ಮಾನಿಯಾ|ಆರ್ಕೈವ್|बालसाहित्य|उस्मानिया|आर्काइव")
    files = [path for path in PAGE.rglob("*") if path.suffix in (".js", ".css", ".html", ".json")]
    assert len(files) > 100 and [path.name for path in files if names.search(path.read_text(encoding="utf-8"))] == []


@pytest.fixture(scope="module")
def books(tmp_path_factory):
    folder = tmp_path_factory.mktemp("three")
    return together(night_in(folder / "first"), second_in(folder / "beside"), third_in(folder))


@CODES
async def test_a_page_is_told_it_of_this_book_alone_and_of_its_pictures_that_they_are_printed(tmp_path, books, code):
    async def got(address):
        async with server.http.get(server.address + address) as answer:
            assert answer.status == 200
            return await answer.json()

    async with running(tmp_path, books) as server:
        nights = [await got(address) for address in (f"/night/{code}.json", f"/book/hungry_stones/night/1/{code}.json", f"/book/{KEY}/night/1/{code}.json")]
        assert [night.get("comes_from") for night in nights] == [None, None, ITS[code]] and ["comes_from" in night for night in nights] == [False, False, True]
        assert [set(night["pictures"]) for night in nights] == [{"by_ear", "plates"}, {"by_ear", "plates"}, {"by_ear", "plates", "printed"}] and nights[2]["pictures"]["printed"] is True
        told = (await got(f"/shelf/{code}.json"))["books"]
        assert {book["id"]: book["comes_from"] for book in told if "comes_from" in book} == {KEY: ITS[code]}
