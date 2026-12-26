"""The wall round what is sent. On the picture and beside it go the book's cards of the night, the name of her own row, one sentence and the bare address of the app; never what
she asked herself, a letter, a club's or a friend's name, or the address of a club, which is its key. A club with a name, a friend, a letter and a card of her own stand here."""

import json

import pytest

from tests.page_alone_browser import alone, browser, opens, tap  # noqa: F401
from tests.page_cards_server import NIGHT, OWN
from tests.page_kept_browser import COPIES, NO_SHEET, PAINTS, REFUSES, SAYS_NO, SENTENCE, TAKES, finished, on_it, the_picture, to_the_picture
from tests.page_server import LINK

pytestmark = pytest.mark.browser
CODES = pytest.mark.parametrize("code", ["en", "kn"])
CLUB, FRIEND, LETTER = "Zibbledorf readers", "Quillan", "The thread went round the tree and I cried."
OF_A_CLUB = "localStorage.setItem('club:%s', JSON.stringify(%s)); localStorage.setItem('last-club', '%s');" % (
    LINK, json.dumps({"secret": "of-the-club", "name": CLUB, "colour": 3, "way": "letters", "wrote": True, "friend": FRIEND, "draft": LETTER}), LINK,
)  # fmt: skip
NEVER = [CLUB, FRIEND, LETTER, LINK, "/c/", "club", "#", "?", "s3cret", "of-the-club", *(OWN[name][code] for name in ("question", "answer", "quote") for code in ("en", "kn"))]
WORDS = {
    "en": ["What I kept from it", "Shyam’s Mother, Milestone One", "Shravan", "Smaran", "Asha"],
    "kn": ["ನನ್ನ ನೆನಪಲ್ಲಿ ಉಳಿದದ್ದು", "ಶ್ಯಾಮನ ತಾಯಿ, ಮೈಲಿಗಲ್ಲು 1", "ಶ್ರವಣ", "ಸ್ಮರಣ", "Asha"],
}


def everything_else(one):
    return [bad for bad in NEVER if bad in one]


@CODES
@pytest.mark.parametrize("sheet", [TAKES, SAYS_NO, REFUSES], ids=["the picture", "the words", "first one, then the other"])
def test_on_the_picture_and_with_it_stand_the_nights_cards_her_name_one_sentence_and_the_bare_address(alone, opens, code, sheet):  # noqa: F811
    """She comes with more in her address than belongs there, and her own card is of today."""
    finished(alone, code, held=[OWN, *NIGHT]).club_light = True
    page = opens(script=PAINTS + OF_A_CLUB + sheet, wait="[data-press=share_kept]", locale=f"{code}-IN")
    page.evaluate("history.replaceState(null, '', '/?from=zibbledorf#of-the-club')")
    to_the_picture(page)
    stands, cards = on_it(page), " ".join(f"{card['title'][code]} {card['quote'][code]}" for card in reversed(NIGHT))
    assert " ".join(stands) == " ".join([cards, *WORDS[code]]), "this, whole, and nothing else"
    tap(page, "send_kept")
    if sheet == REFUSES:
        page.wait_for_selector("[data-press=keep_picture]")
        tap(page, "send_kept")
    page.wait_for_selector("[data-press=to_the_book]")
    for given in page.evaluate("window.handed.map(({ keys, text, files }) => ({ keys, text, names: files.map(({ name }) => name) }))"):
        assert given["text"] == f"{SENTENCE[code]}\n{alone.address}", "and the address ends with the name of the machine"
        assert set(given["keys"]) <= {"text", "files"} and everything_else(json.dumps(given, ensure_ascii=False)) == []
    assert everything_else(" ".join(stands)) == [] and everything_else(page.locator("#app").inner_html().replace(' src="blob:', "").replace("#", "")) == []


def test_what_is_copied_or_held_has_the_bare_address_too(alone, opens):  # noqa: F811
    finished(alone)
    page = opens(script=NO_SHEET + COPIES, wait="[data-press=share_kept]")
    page.evaluate("history.replaceState(null, '', '/?from=zibbledorf#of-the-club')")
    to_the_picture(page)
    tap(page, "copy_words")
    page.wait_for_function("window.copied.length > 0")
    assert page.evaluate("window.copied") == [f"{SENTENCE['en']}\n{alone.address}"]
    page.evaluate("Object.defineProperty(navigator, 'clipboard', { configurable: true, value: undefined })")
    tap(page, "copy_words")
    page.wait_for_selector(".the-words")
    assert page.locator(".the-words span").inner_text() == alone.address


def test_the_server_is_asked_for_the_nights_cards_and_told_nothing_of_what_becomes_of_them(alone, opens):  # noqa: F811
    page = the_picture(alone, opens, script=TAKES)
    before = [message["t"] for message in alone.heard]
    assert before.count("night_cards") == 1 and "cards" not in before, "never her own cards"
    asked = []
    page.on("request", lambda one: asked.append(one.url))
    tap(page, "send_kept")
    page.wait_for_selector("[data-press=to_the_book]")
    tap(page, "to_the_book")
    page.wait_for_timeout(200)
    assert [message["t"] for message in alone.heard][len(before):] == [] and [url for url in asked if not url.startswith("blob:")] == []
