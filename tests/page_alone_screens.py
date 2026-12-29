"""Every screen of somebody who reads alone, and how a page is brought to it. The tests go through all of them; so do the pictures.

    PICTURES=1 python -m tests.page_alone_screens <folder> [a part of a name, or =name ...]

Where the book is read, a photograph shows the book itself, its lines and its pictures; the tests read a made-up one whose pictures are of one colour.
"""

import sys
from pathlib import Path

from tests.page_alone_book import the_book
from tests.page_alone_browser import asks_aloud, scroll_to
from tests.page_alone_photographs import photograph
from tests.page_alone_presses import PAPER
from tests.page_alone_texts import AHEAD, ALOUD, ALOUD_ANSWER, HELD, LINE, TEXTS, TYPED, TYPED_ANSWER, a_book, so_long
from tests.page_browser import settle
from tests.page_cards_server import NIGHT
from tests.page_server import FIRST
from tests.page_texts import LONG_LINE


def _tap(page, name):
    button = page.locator(f'button[data-press="{name}"]').first
    button.wait_for()
    page.wait_for_timeout(850)
    button.click()


# Each takes the server and the language, says how things stand, and gives back what is left to do on the page.


def first_screen(server, code):
    server.you = None


def next_day(server, code):
    server.be(code, line=LINE)


def next_day_by_eye(server, code):
    server.be(code, way="eye", line=LINE)


def finished(server, code):
    """She has come to the last line before, and not begun anew: her three cards come today."""
    server.be(code, line=server.last).hold(*NIGHT)


def listening(server, code):
    server.be(code, line=LINE)
    return lambda page: _tap(page, "go_on")


def _the_longest_here(server):
    """The longest line of the book stands at her line, whichever book it is."""
    server.read({code: {**part, "lines": {**part["lines"], str(LINE): LONG_LINE[code]}} for code, part in server.night.items()})


def listening_to_a_long_line(server, code):
    _the_longest_here(server)
    return listening(server, code)


def held_back(server, code):
    server.be(code, line=LINE)

    def go(page):
        page.evaluate("() => { HTMLMediaElement.prototype.play = async () => { throw new DOMException('no', 'NotAllowedError'); }; }")
        _tap(page, "go_on")
        page.wait_for_selector('button[data-press="listen"]')

    return go


def stopped(server, code):
    go = listening(server, code)
    return lambda page: (go(page), _tap(page, "pause"))


def stopped_at_a_long_line(server, code):
    _the_longest_here(server)
    return stopped(server, code)


def no_connection(server, code):
    go = listening(server, code)

    def lost(page):
        go(page)
        server.drop(stay_away=True)
        page.wait_for_timeout(300)  # what was on its way has come
        page.evaluate("() => { const now = Date.now; Date.now = () => now() + 26000; }")
        page.wait_for_selector(".seeking")

    return lost


def _aloud(server, code, *messages, way="ear"):
    server.be(code, line=LINE, way=way)

    def go(page):
        _tap(page, "go_on")
        asks_aloud(page)
        page.wait_for_function("window.call?.room")
        page.evaluate("call.join('svaram')")
        page.wait_for_function("window.call.published.length > 0")
        for message in messages:
            page.evaluate("message => call.svaram(message)", {"ask": server.asks, **message})

    return go


def about_to_ask(server, code):
    """The screen to which "Ask the book" leads: no microphone is open yet."""
    server.be(code, line=LINE)
    return lambda page: (_tap(page, "go_on"), _tap(page, "ask"), page.wait_for_selector("[data-hold]"))


def held_too_short(server, code):
    go = about_to_ask(server, code)
    return lambda page: (go(page), page.locator("[data-hold]").click(), page.wait_for_timeout(300))


def asking_aloud(server, code):
    return _aloud(server, code, {"t": "heard", "text": ALOUD[code]})


def asking_aloud_before_a_word(server, code):
    return _aloud(server, code)


def not_heard(server, code):
    return _aloud(server, code, {"t": "nothing"})


def phone_asks(server, code):
    server.be(code, line=LINE)

    def go(page):
        page.evaluate("window.phone.answer = 'wait'")
        _tap(page, "go_on")
        asks_aloud(page, opens=False)
        page.wait_for_timeout(500)

    return go


def no_microphone(server, code):
    server.be(code, line=LINE)

    def go(page):
        page.evaluate("window.phone.answer = 'no'")
        _tap(page, "go_on")
        asks_aloud(page, opens=False)
        page.wait_for_selector(".asks textarea")

    return go


def thinking(server, code):
    return _aloud(server, code, {"t": "thinking", "q": 7, "text": ALOUD[code]})


def _later(page, seconds):
    """So much later by the page's own clock."""
    page.evaluate("more => { const now = Date.now; Date.now = () => now() + more; }", seconds * 1000)


def no_answer_yet(server, code):
    go = thinking(server, code)

    def waits(page):
        go(page)
        _later(page, 11)
        page.wait_for_selector('button[data-press="retry"]')

    return waits


def answered_aloud(server, code):
    said = {"t": "answer", "q": 7, "text": ALOUD_ANSWER[code], "kind": "answer"}
    return _aloud(server, code, {"t": "thinking", "q": 7, "text": ALOUD[code]}, said)


def not_yet(server, code):
    said = {"t": "answer", "q": 7, "text": HELD[code], "kind": "held"}
    return _aloud(server, code, {"t": "thinking", "q": 7, "text": AHEAD[code]}, said)


def reading_myself(server, code):
    server.be(code, line=FIRST + 1, furthest=FIRST + 1)

    def go(page):
        _tap(page, "go_on")
        _tap(page, "read")
        page.wait_for_selector(".page")
        settle(page)
        page.evaluate("document.querySelector('.page').scrollTop = 0")

    return go


def reading_ahead(server, code):
    server.be(code, line=FIRST, furthest=FIRST, way="eye")

    def go(page):
        _tap(page, "go_on")
        page.wait_for_selector(".page")
        settle(page)
        scroll_to(page, FIRST + 38)
        page.wait_for_selector('button[data-press="read_far"]')

    return go


def listened_up_to_here(server, code):
    """From listening she goes over to the text."""
    server.be(code, line=LINE)
    return lambda page: (_tap(page, "go_on"), _tap(page, "read"), page.wait_for_selector(".kept"))


def reading_without_a_connection(server, code):
    server.be(code, line=LINE, way="eye")

    def go(page):
        _tap(page, "go_on")
        server.drop(stay_away=True)
        page.wait_for_timeout(300)  # what was on its way has come
        _later(page, 26)
        page.wait_for_selector(".seeking")

    return go


def the_end_of_the_text(server, code):
    server.read(a_book(), None)  # Milestone One alone: where Two is here the book goes on, and there is no end
    server.be(code, line=server.last, way="eye", finished=False)
    return lambda page: _tap(page, "go_on")


def _types(server, code, then=lambda page: None):
    server.be(code, line=LINE, way="eye")

    def go(page):
        _tap(page, "go_on")
        _tap(page, "ask")
        _tap(page, "type")
        page.locator("textarea").fill(TYPED[code])
        then(page)
        page.evaluate("document.documentElement.style.setProperty('--seen', innerHeight - (innerHeight > 740 ? 300 : 270) + 'px')")

    return go


def typing(server, code):
    return _types(server, code)


def typing_that_did_not_work(server, code):
    server.why = {"typed": "busy"}
    return _types(server, code, lambda page: (_tap(page, "send"), page.wait_for_selector(".notice:not(:empty)")))


def typing_at_length(server, code):
    go = _typed_at_length(_types(server, code), code)
    return lambda page: (go(page), page.evaluate("document.querySelector('textarea').blur()"))


def _ahead(server, code, then):
    """She has flung the text far ahead of what she has read, and asks from there."""
    go = reading_ahead(server, code)
    return lambda page: (go(page), _tap(page, "ask"), _tap(page, "type"), page.locator("textarea").fill(TYPED[code]), then(page))


def asking_aloud_ahead(server, code):
    go = reading_ahead(server, code)
    return lambda page: (go(page), asks_aloud(page))


def about_to_ask_ahead(server, code):
    go = reading_ahead(server, code)
    return lambda page: (go(page), _tap(page, "ask"), page.wait_for_selector("[data-hold]"))


def typing_ahead(server, code):
    return _ahead(server, code, lambda page: None)


def asked_ahead(server, code):
    server.answer = {"kind": "answer", "text": TYPED_ANSWER[code], "book": TEXTS[code][1], "sound": "Vq0w"}
    return _ahead(server, code, lambda page: (_tap(page, "send"), page.wait_for_selector(".quoted")))


def _written(server, code, way, then=".quoted", **answer):
    server.be(code, line=LINE, way=way)
    server.answer = {"kind": "answer", "text": TYPED_ANSWER[code], "book": TEXTS[code][1], "sound": "Vq0w", **answer}

    def go(page):
        _tap(page, "go_on")
        _tap(page, "ask")
        _tap(page, "type")
        page.locator("textarea").fill(TYPED[code])
        _tap(page, "send")
        page.wait_for_selector(then)

    return go


def asked_on_the_page(server, code):
    return _written(server, code, "eye")


def asked_on_the_page_not_yet(server, code):
    return _written(server, code, "eye", kind="held", text=HELD[code], book=None, sound=None)


def the_books_line_alone(server, code):
    return _written(server, code, "eye", kind="line", text="", sound=None)


def typed_while_listening(server, code):
    return _written(server, code, "ear")


def a_long_answer_on_the_page(server, code):
    go = _written(server, code, "eye", text=so_long(code, 420), book=LONG_LINE[code])
    return _typed_at_length(go, code)


def a_long_answer_while_listening(server, code):
    return _typed_at_length(_written(server, code, "ear", text=so_long(code, 420), book=LONG_LINE[code]), code)


def _typed_at_length(go, code):
    def at_length(page):
        page.evaluate("text => (window.atLength = text)", so_long(code, 300))
        page.evaluate("""() => document.addEventListener("input", ({ target }) => {
          if (target.value !== window.atLength) { target.value = window.atLength; target.dispatchEvent(new Event("input", { bubbles: true })); }
        }, true)""")
        go(page)

    return at_length


def a_long_answer_aloud(server, code):
    said = {"t": "answer", "q": 7, "text": so_long(code, 420), "kind": "answer"}
    return _aloud(server, code, {"t": "thinking", "q": 7, "text": so_long(code, 200)}, said)


def a_long_question_aloud(server, code):
    return _aloud(server, code, {"t": "heard", "text": so_long(code, 200)})


def a_long_question_that_is_thought_about(server, code):
    return _aloud(server, code, {"t": "thinking", "q": 7, "text": so_long(code, 200)})


def the_end(server, code):
    server.read(a_book(), None)
    server.be(code, line=server.last, finished=False)
    return lambda page: (_tap(page, "go_on"), page.wait_for_selector(".phone.the-end"))


def talking_is_over(server, code):
    server.be(code, line=LINE)
    server.over = "talk"
    return lambda page: (_tap(page, "go_on"), _tap(page, "ask"))


def talking_does_not_work(server, code):
    server.be(code, line=LINE)
    server.why = {"ask": "calls"}
    return lambda page: (_tap(page, "go_on"), asks_aloud(page, opens=False), page.wait_for_selector(".answer"))


def talking_is_over_by_eye(server, code):
    server.be(code, line=LINE, way="eye")
    server.over = "talk"
    return lambda page: (_tap(page, "go_on"), _tap(page, "ask"), page.wait_for_selector("textarea"))


def talking_does_not_work_by_eye(server, code):
    server.be(code, line=LINE, way="eye")
    server.why = {"ask": "calls"}
    return lambda page: (_tap(page, "go_on"), asks_aloud(page, opens=False), page.wait_for_selector("textarea"))


def no_more_questions(server, code):
    return _written(server, code, "eye", ".headline", kind="over", text="", book=None, sound=None)


def no_more_questions_while_listening(server, code):
    server.be(code, line=LINE)
    server.over = "all"
    return lambda page: (_tap(page, "go_on"), _tap(page, "ask"))


def too_many_new_people(server, code):
    server.you = None
    server.why = {"begin": "people"}
    return lambda page: (_tap(page, "begin"), page.wait_for_selector(".notice:not(:empty)"))


SCREENS = {
    name: value
    for name, value in list(globals().items())
    if callable(value) and getattr(value, "__module__", None) == __name__ and value.__code__.co_varnames[:2] == ("server", "code") and not name.startswith("_")
}


def bring(name, server, code, opens, screens=SCREENS, itself=False, **phone):
    """The page of a phone that shows this screen. `itself`: of the book itself."""
    server.speaks(code)
    the_book(server) if itself else server.read(a_book())
    then = screens[name](server, code)
    page = opens(locale=f"{code}-IN", **phone)
    settle(page)
    if then:
        then(page)
    page.wait_for_timeout(200)
    return page


def pictures(folder, wanted, screens=SCREENS):
    photograph(folder, wanted, screens, lambda name, *more, **phone: bring(name, *more, screens, screens is SCREENS and name in PAPER, **phone))


if __name__ == "__main__":
    pictures(Path(sys.argv[1]), sys.argv[2:])
