"""Every screen of "What I kept from it", and how a page is brought to it. The tests go through all of them; so do the pictures.

    PICTURES=1 python -m tests.page_kept_screens <folder> [a part of a name, or =name ...]

A photograph shows the three cards that the book gives; the tests read them too, for they are what has to have room.
"""

import sys
from pathlib import Path

from book.cards import GIVEN, cards_file, load_cards
from book.reading import Night
from tests import page_cards_screens
from tests.page_alone_book import called_as_in_the_book
from tests.page_alone_photographs import photograph
from tests.page_alone_texts import a_book, a_second
from tests.page_browser import settle
from tests.page_cards_server import NIGHT, NIGHT_TWO
from tests.page_hindi import LANGUAGES, hindi_too
from tests.page_kept_browser import COPIES, KEEPS, NO_CLIPBOARD, NO_SHEET, SAYS_NO, TAKES, a_card, finished, longest

LONG_NAME = "Venkatalakshmi Subrahmanyam Chandrasekha"
NAME = {"en": "Asha", "kn": "ಆಶಾ"}
MORE = [
    a_card(20, {"en": "What his mother asked him to do", "kn": "ಅಮ್ಮ ಅವನಿಗೆ ಹೇಳಿದ ಮಾತು"}, {
        "en": "There is no shame in doing the work of God, but a person should feel ashamed to do a sin.", "kn": "ದೇವರ ಕೆಲಸ ಮಾಡುವುದರಲ್ಲಿ ನಾಚಿಕೆ ಇಲ್ಲ, ಪಾಪ ಮಾಡಲು ನಾಚಿಕೆ ಪಡಬೇಕು."}),
    a_card(21, {"en": "Nobody laughed at the little boy", "kn": "ಆ ಹುಡುಗನನ್ನು ಯಾರೂ ನಗಲಿಲ್ಲ"}, {
        "en": "The women under the banyan tree looked at him, and then told all their own sons about him.", "kn": "ಆಲದ ಮರದ ಕೆಳಗಿನ ಹೆಂಗಸರು ಅವನನ್ನು ನೋಡಿ ತಮ್ಮ ಮಕ್ಕಳಿಗೆಲ್ಲ ಹೇಳಿದರು."}),
]  # fmt: skip


def the_books_own(number=1):
    """The cards that whoever finishes this night is given, as the book's file has them."""
    night = Night().in_the_making(number)
    given = [card for card in load_cards(cards_file(night.part, night.folder, number)) if not card.dropped][:GIVEN]
    return hindi_too([{**NIGHT[0], "title": card.title, "quote": {code: night.lines(code)[card.line] for code in LANGUAGES if night.lines(code)}, "drawing": card.drawing} for card in given])


def _tap(page, name):
    page_cards_screens._tap(page, name)


def _wait(page, what):
    page.wait_for_selector(what)
    page.wait_for_timeout(120)


def _stands(server, code, *, night=None, name=None):
    finished(server, code, night=night or the_books_own(), name=NAME[code] if name is None else name)


def _open(page, ready=".picture img"):
    _tap(page, "share_kept")
    _wait(page, ready)


# Each takes the server and the language, says how things stand, and gives back (what the phone can do, what is left to do on the page).


def as_drawn(server, code, **more):
    _stands(server, code, **more)
    return TAKES, _open


# ---- with Night Two finished too: hers is the newest, and one quiet press leads to the other


def of_two(server, code):
    finished_both(server, code)
    return TAKES, _open


def of_two_was_sent(server, code):
    script, _ = of_two(server, code)
    return script, lambda page: (_open(page), _tap(page, "send_kept"), _wait(page, "[data-press=to_the_book]"))


def of_two_and_nothing_takes_it(server, code):
    finished_both(server, code)
    return NO_SHEET + COPIES + KEEPS, lambda page: (_open(page), _tap(page, "keep_picture"), _wait(page, ".notice:not(:empty)"))


def the_other_ones(server, code):
    script, _ = of_two(server, code)
    return script, lambda page: (_open(page), _tap(page, "kept_of"), page.wait_for_timeout(300), _wait(page, ".picture img"))


def change_it_of_two(server, code):
    script, _ = of_two(server, code)
    return script, lambda page: (_open(page), _tap(page, "change_kept"), _wait(page, ".to-choose"))


def finished_both(server, code):
    server.read(a_book(), a_second())
    called_as_in_the_book(server)
    server.be(code, line=server.book.numbered(2).last).hold(*NIGHT, *NIGHT_TWO, due=3)
    server.kept, server.kept_of_two, server.own_name = the_books_own(), the_books_own(2), NAME[code]


def one_card(server, code):
    _stands(server, code, night=the_books_own()[1:2])
    return TAKES, _open


def the_longest(server, code):
    return as_drawn(server, code, night=[longest(k) for k in range(3)], name=LONG_NAME)


def being_made(server, code):
    _stands(server, code)
    return TAKES, lambda page: (page.evaluate("() => { document.fonts.load = () => new Promise(() => {}); }"), _open(page, ".being-made [role=status]"))  # the picture is taken within three seconds


def was_sent(server, code):
    _stands(server, code)
    return TAKES, lambda page: (_open(page), _tap(page, "send_kept"), _wait(page, "[data-press=to_the_book]"))


def takes_no_file(server, code):
    _stands(server, code)
    return SAYS_NO, _open


def takes_no_file_and_was_kept(server, code):
    _stands(server, code)
    return SAYS_NO + KEEPS, lambda page: (_open(page), _tap(page, "keep_picture"), _wait(page, "[data-press=to_the_book]"))


def no_sheet(server, code):
    _stands(server, code)
    return NO_SHEET + COPIES + KEEPS, lambda page: (_open(page), _tap(page, "keep_picture"), _wait(page, ".notice:not(:empty)"))


def copied(server, code):
    _stands(server, code)
    return NO_SHEET + COPIES, lambda page: (_open(page), _tap(page, "copy_words"), _wait(page, ".notice:not(:empty)"))


def words_to_hold(server, code):
    _stands(server, code)
    return NO_SHEET + NO_CLIPBOARD, lambda page: (_open(page), _tap(page, "copy_words"), _wait(page, ".the-words"))


def no_connection(server, code):
    _stands(server, code)
    server.silent.add("night_cards")
    return TAKES, lambda page: _open(page, ".no-cards")


def change_it(server, code, choose=(), **more):
    _stands(server, code, **more)

    def go(page):
        _open(page)
        _tap(page, "change_kept")
        _wait(page, ".to-choose")
        for number in choose:
            page.locator(f'[data-press=choose_card][data-value="{number}"]').click()
        page.wait_for_timeout(120)

    return TAKES, go


def one_taken_away(server, code):
    return change_it(server, code, [2])


def one_stays(server, code):
    return change_it(server, code, [1, 3, 2])


def three_fit(server, code):
    return change_it(server, code, [5], night=[*the_books_own(), *MORE])


def a_long_name(server, code):
    return change_it(server, code, name=LONG_NAME)


def her_name(server, code):
    script, go = change_it(server, code)

    def types(page):
        go(page)
        page.locator("input").click()
        page.evaluate(
            "() => { Object.defineProperty(visualViewport, 'height', { get: () => innerHeight - (innerHeight > 740 ? 336 : 270), configurable: true });"
            " visualViewport.dispatchEvent(new Event('resize')); }"
        )
        _wait(page, ".changing.typed")

    return script, types


def a_cards_back(server, code):
    _stands(server, code)
    server.held.clear()
    server.hold({**NIGHT[0], **{name: the_books_own()[2][name] for name in ("title", "quote", "drawing")}})
    return TAKES, lambda page: (_tap(page, "cards"), _wait(page, ".keep"), _tap(page, "show"), _wait(page, ".turned [data-press=send_card], .crown [data-press=send_card]"))


SCREENS = {one.__name__: one for one in (
    as_drawn, one_card, the_longest, being_made, was_sent, takes_no_file, takes_no_file_and_was_kept, no_sheet, copied, words_to_hold, no_connection, change_it, one_taken_away, one_stays,
    three_fit, a_long_name, her_name, a_cards_back, of_two, of_two_was_sent, of_two_and_nothing_takes_it, the_other_ones, change_it_of_two,
)}  # fmt: skip


def bring(name, server, code, opens, **phone):
    server.speaks(code)
    script, then = SCREENS[name](server, code)
    page = opens(locale=f"{code}-IN", script=script, wait="[data-press=share_kept]", **phone)
    settle(page)
    then(page)
    page.wait_for_timeout(200)
    return page


if __name__ == "__main__":
    photograph(Path(sys.argv[1]), sys.argv[2:], SCREENS, bring)
