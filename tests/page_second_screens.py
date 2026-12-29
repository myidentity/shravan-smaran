"""Every screen of the second book, and how a page is brought to it: its first screen, "Where were we?", the reading, both ends, the moons, its cards, the picture of what she kept, and the shelf
with two books that can be read. The tests go through all of them; so do the pictures, which show the book itself, its lines and its pictures.

    PICTURES=1 python -m tests.page_second_screens <folder> [a part of a name, or =name ...]
"""

import json
import sys
from pathlib import Path

from book.books import BOOKS
from book.cards import cards_file, load_cards
from book.night import lines_in
from book.one_night import called_file
from book.pictures import load_pictures, pictures_file
from tests.page_alone_browser import tap
from tests.page_alone_photographs import photograph
from tests.page_alone_presses import BOOK
from tests.page_alone_texts import HELD, a_book
from tests.page_browser import settle
from tests.page_cards_server import OF_THE_SECOND
from tests.page_hindi import hindi_too
from tests.page_second_book import AT, FIRST_BOOK, SECOND_BOOK, a_night_of_the_second
from tests.page_server import a_sound
from tests.page_shelf_screens import MOOD, books, says, to_the_shelf

START, INSIDE, LONGEST = 10001, 10024, 10028
MANY, A_LINE = 52, 9.4  # lines of the part, and seconds each takes: eight minutes
LATER = {"due": 3}
OF_THIS_BOOK = {"en": "Why does nobody live in the palace?", "kn": "ಅರಮನೆಯಲ್ಲಿ ಯಾರೂ ಯಾಕೆ ಇರುವುದಿಲ್ಲ?"}


def the_book_itself(server):
    """Its part as it is read: the lines, the name and the pictures. The sound is made up."""
    book = BOOKS[SECOND_BOOK]
    texts = {code: lines_in(code, book=book) for code in ("en", "kn", "hi")}
    table = load_pictures(pictures_file(1, book.folder), START, START + MANY - 1)
    called = hindi_too(json.loads(called_file(book.folder, 1).read_text(encoding="utf-8")))
    pictures = {way: {str(line): f"{AT}/picture/{table.folder}/{name}.webp" for line, name in rows.items()} for way, rows in (("by_ear", table.by_ear), ("plates", table.plates))}
    parts = a_night_of_the_second(lines=MANY, seconds_a_line=A_LINE, texts=texts)
    server.read_second({code: {**part, "called": called[code], "pictures": pictures} for code, part in parts.items()}, a_sound)
    server.its_cards = hindi_too(_its_cards(book, texts)) or OF_THE_SECOND
    there = server.folder / "second" / "pictures" / table.folder
    if not there.exists():
        there.symlink_to(book.folder / "pictures" / table.folder)


def _its_cards(book, texts):
    """The cards of the part as the server tells them, where they have been made."""
    cards = [card for card in load_cards(cards_file(1, book.folder)) if not card.dropped]
    return [{"number": 5510238890 + k, "from": "night", "book": SECOND_BOOK, "drawing": card.drawing, "question": card.question, "title": card.title, "points": card.points,
             "quote": {code: texts[code][card.line] for code in texts if texts[code]}} for k, card in enumerate(cards)]  # fmt: skip


def made_up(server):
    """As long, of plain sentences."""
    server.its_cards = OF_THE_SECOND
    server.read_second(a_night_of_the_second(lines=MANY, seconds_a_line=A_LINE), a_sound)


def _in(server, code, line=INSIDE, way="ear", finished=None, furthest=None):
    server.be(code, line=line, furthest=furthest, way=way, finished=finished, book=SECOND_BOOK).been(FIRST_BOOK, 258)
    return server


def _finished(server, code, way="ear", finished=None, **how):
    """She has come to its last line, and has its three cards."""
    return _in(server, code, START + MANY - 1, way, finished).hold(*server.its_cards, **(how or LATER))


# Each takes the server and the language, says how things stand, and gives back what is left to do on the page.


def its_first_screen(server, code):
    """Of somebody who is nobody yet."""
    return lambda page: (to_the_shelf(page), tap(page, "open_book", SECOND_BOOK), page.wait_for_selector("[data-press=begin]"), page.wait_for_timeout(300))


def where_were_we(server, code):
    _in(server, code)


def its_lines_do_not_come(server, code):
    server.be(code, line=258)

    def go(page):
        page.context.route("**/book/*/night/**", lambda route: route.fulfill(status=503))
        to_the_shelf(page)
        tap(page, "open_book", SECOND_BOOK)
        page.wait_for_selector(".awaited .seeking")

    return go


def begun_and_its_lines_do_not_come(server, code):
    """Straight from the shelf into it."""
    server.be(code, line=258).brings = books(code, SECOND_BOOK)

    def go(page):
        page.context.route("**/book/*/night/**", lambda route: route.fulfill(status=503))
        to_the_shelf(page)
        says(page, MOOD[code])
        tap(page, "read_book")
        page.wait_for_selector(".sheet .seeking")

    return go


def reading_to_her(server, code):
    _in(server, code)
    return lambda page: (tap(page, "go_on"), page.wait_for_selector(".pic.in img"))


def at_its_longest_line(server, code):
    _in(server, code, LONGEST)
    return lambda page: (tap(page, "go_on"), page.wait_for_selector(".pic.in img"))


def stopped(server, code):
    go = reading_to_her(server, code)
    return lambda page: (go(page), tap(page, "pause"))


def by_herself(server, code):
    _in(server, code, way="eye")
    return lambda page: (tap(page, "go_on"), page.wait_for_selector(".page"))


def answered(server, code):
    _in(server, code, way="eye").answer = {"kind": "held", "text": HELD[code], "book": server.second_nights[code]["lines"][str(INSIDE)], "sound": None}

    def go(page):
        tap(page, "go_on")
        tap(page, "ask")
        tap(page, "type")
        page.locator("textarea.ask").fill(OF_THIS_BOOK[code])
        tap(page, "send")
        page.wait_for_selector(".rests")

    return go


def its_end(server, code):
    _finished(server, code, finished=False)
    return lambda page: (tap(page, "go_on"), page.wait_for_selector(".phone.the-end"))


def its_end_by_eye(server, code):
    _finished(server, code, "eye", finished=False)
    return lambda page: (tap(page, "go_on"), page.wait_for_selector(".at-the-last-line [data-press=share_kept]"))


def its_end_by_eye_with_cards(server, code):
    _finished(server, code, "eye", finished=False, new=True)
    return lambda page: (tap(page, "go_on"), page.wait_for_selector(".at-the-last-line [data-press=cards]"))


def its_moons(server, code):
    _finished(server, code)


def its_card(server, code):
    _finished(server, code, new=True)
    return lambda page: (tap(page, "cards"), page.wait_for_selector("[data-press=show]"))


def the_back_of_its_card(server, code):
    go = its_card(server, code)
    return lambda page: (go(page), tap(page, "show"), page.wait_for_selector(".turned"))


def its_card_while_the_first_is_open(server, code):
    server.be(code, line=258).been(SECOND_BOOK, START + MANY - 1, finished=True).hold(*server.its_cards, new=True)
    return lambda page: (tap(page, "cards"), page.wait_for_selector("[data-press=show]"), page.wait_for_timeout(300))


def no_cards_yet(server, code):
    """She is inside it, and has finished nothing."""
    server.be(code, line=INSIDE, book=SECOND_BOOK)
    return lambda page: (tap(page, "cards"), page.wait_for_selector(".resting"))


def its_cards_are_done(server, code):
    _finished(server, code, new=True)

    def go(page):
        tap(page, "cards")
        for _ in server.its_cards:
            tap(page, "show")
            tap(page, "remembered")
        page.wait_for_selector(".resting")

    return go


def what_she_kept(server, code):
    _finished(server, code).own_name = "Asha"
    server.kept_of_the_second = list(server.its_cards)
    return lambda page: (tap(page, "share_kept"), page.wait_for_selector(".picture img"), page.wait_for_timeout(100))


def what_goes_on_it(server, code):
    go = what_she_kept(server, code)
    return lambda page: (go(page), tap(page, "change_kept"), page.wait_for_selector(".to-choose"))


def the_shelf_of_a_newcomer(server, code):
    return to_the_shelf


def the_shelf_inside_both(server, code):
    _in(server, code)
    return to_the_shelf


def the_shelf_when_it_is_finished(server, code):
    _finished(server, code)
    return to_the_shelf


def _asked(server, code, *names):
    server.brings = books(code, *names)
    return lambda page: (to_the_shelf(page), says(page, MOOD[code]), page.wait_for_selector(".three-found"))


def found_by_a_newcomer(server, code):
    return _asked(server, code, SECOND_BOOK)


def found_inside_both(server, code):
    _in(server, code)
    return _asked(server, code, SECOND_BOOK, FIRST_BOOK, "gitanjali")


READING = {
    "begun_and_its_lines_do_not_come": f"{BOOK} again ask pause", "reading_to_her": f"{BOOK} again ask pause", "at_its_longest_line": f"{BOOK} again ask pause", "stopped": f"{BOOK} ask enough go_on", "by_herself": f"{BOOK} restart ask",
    "answered": "back restart type go_on", "its_end": "leave read restart share_kept ask shelf", "its_end_by_eye": f"{BOOK} restart share_kept ask shelf",
    "its_end_by_eye_with_cards": f"{BOOK} restart share_kept ask shelf cards",
}  # fmt: skip
OF_THE_BOOK = {one.__name__: one for one in (
    its_first_screen, where_were_we, its_lines_do_not_come, begun_and_its_lines_do_not_come, reading_to_her, at_its_longest_line, stopped, by_herself, answered, its_end, its_end_by_eye, its_end_by_eye_with_cards, its_moons,
    its_card, the_back_of_its_card, no_cards_yet, its_cards_are_done, what_she_kept, what_goes_on_it,
)}  # fmt: skip
OF_BOTH = {one.__name__: one for one in (
    its_card_while_the_first_is_open, the_shelf_of_a_newcomer, the_shelf_inside_both, the_shelf_when_it_is_finished, found_by_a_newcomer, found_inside_both,
)}  # fmt: skip
SCREENS = {**OF_THE_BOOK, **OF_BOTH}


def bring(name, server, code, opens, itself=True, **phone):
    """The page of a phone that shows this screen. `itself`: of the book itself."""
    server.speaks(code)
    server.read(a_book())
    (the_book_itself if itself else made_up)(server)
    then = SCREENS[name](server, code)
    page = opens(locale=f"{code}-IN", **phone)
    settle(page)
    if then:
        then(page)
    page.wait_for_timeout(400)
    return page


if __name__ == "__main__":
    photograph(Path(sys.argv[1]), sys.argv[2:], SCREENS, bring)
