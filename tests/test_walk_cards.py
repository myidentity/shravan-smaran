"""Smaran, through all three parts: the cards of the night, and what somebody asked the book, on their days. The real page, the real server and what answers in
writing, with a made-up LiveKit and a made-up Sarvam; the server's clock is turned on by days, and the server started anew each time. From the bare address
and in a club, in both languages; every step is pressed, and the page is loaded again only where somebody closes it and comes back."""

import json
from datetime import datetime, timedelta

import pytest

from book.day import INDIA
from server.club import main as make_club
from server.live import Times
from tests.club_phone import ClubPhone
from tests.hand import FORGOT, REMEMBERED, Hand
from tests.made_call import LIBRARY, running
from tests.made_night import LAST
from tests.page_alone_browser import scroll_to, seen, tap
from tests.page_browser import FONTS, _font, browser, wait_for  # noqa: F401
from tests.phone import of_night, words_in
from tests.test_walk_alone import A_DAY, ANSWER, SECRET, TYPED, Alone, Clock, Sarvams, a_voice
from tests.worker_stand_ins import purse_in
from worker.written import WrittenAnswers

pytestmark = pytest.mark.browser
INVITER, GUEST, CLUB = "Rajesh", "Meera", "Sunday readers"
RESTS_ON = 5  # the line that the made-up Sarvam puts under every answer


class AtNoon(Clock):
    """It begins at the next noon in India, so that no day turns in the middle of a walk but where a walk turns it."""

    def __init__(self):
        super().__init__()
        now = datetime.now(INDIA)
        noon = (now + timedelta(days=1)).replace(hour=12, minute=0, second=0, microsecond=0)
        self.ahead = (noon - now).total_seconds()


@pytest.fixture(params=["en", "kn"])
def alone(request, tmp_path, one_night, browser, monkeypatch):  # noqa: F811
    monkeypatch.setattr("tests.test_walk_alone.Clock", AtNoon)
    with Alone(tmp_path, one_night, browser, request.param) as app:  # nothing after Milestone One is here: there its cards come by themselves
        yield app


def turns_what_was_asked(hand, away, how, asked):
    """`asked`: "yesterday", or a day of the week, 0 for Monday."""
    when = hand.words["asked"]
    hand.sees(when[asked] if isinstance(asked, str) else when["on"][asked])
    hand.turns(TYPED, [ANSWER[hand.code], hand.lines[RESTS_ON]], away, how)


def date_of(app):
    return datetime.fromtimestamp(app.clock(), INDIA).date()


def another_day(app, page, days):
    """The page is closed, days go by, the server is started anew, and the page is opened again."""
    page.close()
    app.running.stop()
    app.clock.ahead += days * A_DAY
    app.running.start()
    return Hand(app.open(), app.code, app.night)


def asks(page):
    """In writing, also by ear: only what was answered in writing was proved, and comes back as it was."""
    tap(page, "ask")
    tap(page, "type")
    page.locator("textarea").fill(TYPED)
    tap(page, "send")
    page.wait_for_selector(".answer")


def test_a_night_by_ear_and_the_days_after_it(alone):
    page = alone.open()
    tap(page, "begin", "ear")
    wait_for(page, lambda: alone.her and alone.her["line"] >= RESTS_ON)
    tap(page, "pause")
    asks(page)
    assert not Hand(page, alone.code, alone.night).button("tab_cards").count()
    tap(page, "go_on")
    hand, (one, two, three) = Hand(page, alone.code, alone.night), alone.night.cards()
    wait_for(page, lambda: alone.her["furthest"] == LAST, seconds=20)

    # The evening: one forgotten, one remembered, one left.
    hand.sees(of_night(hand.words["finished_night"], words_in(hand.code)))
    hand.sees(hand.words["so_that_it_stays"][2])
    alone.is_hers(page)
    hand.turns_the_nights(one, 3, FORGOT)
    hand.sees(hand.words["the_next"])
    hand.turns_the_nights(two, 3, REMEMBERED)
    hand.sees(hand.words["the_last"])
    hand.sees(three.question[alone.code])
    assert not hand.shows(SECRET), "what she asked comes on another day"
    alone.is_hers(page)
    page.get_by_role("button", name=words_in(alone.code)["alone"]["label"]["back"]).click()
    hand.sees(of_night(words_in(alone.code)["alone"]["the_end"][0], words_in(alone.code)))

    # The next day: the one that was left, the one she forgot, and what she asked.
    hand = another_day(alone, page, 1)
    alone.is_hers(hand.page)
    hand.opens_the_cards(3)
    alone.is_hers(hand.page)
    hand.turns_the_nights(three, 3, REMEMBERED)
    hand.turns_the_nights(one, 3, REMEMBERED)
    turns_what_was_asked(hand, 3, REMEMBERED, "yesterday")
    hand.is_done(2)
    alone.is_hers(hand.page)

    # The third day: the one she remembered at once; not today.
    hand = another_day(alone, hand.page, 2)
    hand.opens_the_cards(1)
    hand.sees(two.question[alone.code])
    hand.press("not_today")
    hand.sees(hand.words["tomorrow_then"][0])

    # The fourth: all of them, and each stays away a week now.
    hand = another_day(alone, hand.page, 1)
    hand.opens_the_cards(4)
    for card in alone.night.cards():
        hand.turns_the_nights(card, 7, REMEMBERED)
    turns_what_was_asked(hand, 7, FORGOT, (date_of(alone) - timedelta(days=4)).weekday())
    hand.is_done(1)
    assert not any(SECRET in line for line in alone.log.lines), "her words are in no log"


def test_a_card_that_is_always_remembered_goes_up_the_whole_ladder(alone):
    page = alone.open()
    tap(page, "begin", "eye")
    page.wait_for_timeout(1300)
    while seen(page)[-1] < LAST:
        scroll_to(page, seen(page)[-1])
        page.wait_for_timeout(1300)
    hand = Hand(page, alone.code, alone.night)
    hand.press("see")
    for card in alone.night.cards():
        hand.turns_the_nights(card, 3, REMEMBERED)
    for days, away in ((3, 7), (7, 16), (16, 35), (35, 35)):
        hand = another_day(alone, page, days)
        page = hand.page
        hand.opens_the_cards(3)
        for card in alone.night.cards():
            hand.turns_the_nights(card, away, REMEMBERED)
        hand.is_done(away)


# In a club


class Together:
    """A club on two phones: the one who made it reads the night to its end, the other has not begun."""

    def __init__(self, folder, night, browser, code, capsys):  # noqa: F811
        self.folder, self.night, self.code, self.clock, self.typed = folder, night, code, AtNoon(), Sarvams(code)
        self.app = running(
            folder, night, lambda person: Sarvams(code), times=Times(count=0.1), clock=self.clock, make_written=self._written,
        )  # fmt: skip
        self.running = self.app.__enter__()
        make_club(["--inviter", INVITER, "--club", CLUB, "--address", self.running.address, "--db", str(folder / "club.db")], night=night)
        self.link, self.own = capsys.readouterr().out.split()
        self.host, self.friend = self._phone(browser, code), self._phone(browser, {"en": "kn", "kn": "en"}[code])

    def _written(self, app):
        return WrittenAnswers(
            db_path=self.folder / "club.db", night=self.night, client=self.typed, purse=purse_in(self.folder), limits=app.limits,
            clock=self.clock, synthesize=a_voice,
        )  # fmt: skip

    @staticmethod
    def _phone(browser, language):  # noqa: F811
        phone = ClubPhone(browser, language)
        phone.context.route("**/page/js/livekit.js", lambda route: route.fulfill(content_type="text/javascript", body=LIBRARY.read_text()))
        phone.context.route(FONTS, _font)
        return phone

    def another_day(self, days):
        self.host.page.close()
        self.running.stop()
        self.clock.ahead += days * A_DAY
        self.running.start()
        self.host.new_page()
        self.host.open(self.link)
        return Hand(self.host.page, self.code, self.night)

    def clean(self):
        for phone in (self.host, self.friend):
            phone.is_clean(INVITER, GUEST, CLUB)

    def close(self):
        problems = self.host.errors + self.friend.errors
        self.host.close(), self.friend.close()
        self.app.__exit__(None, None, None)
        assert problems == []


@pytest.fixture(params=["en", "kn"])
def together(request, tmp_path, made_night, browser, capsys):  # noqa: F811
    club = Together(tmp_path, made_night, browser, request.param, capsys)
    yield club
    club.close()


def test_in_a_club_the_cards_are_ones_own_and_nobody_else_hears_of_them(together):
    host, friend = together.host, together.friend
    host.open(together.own)
    host.tap("come_in")
    friend.open(together.link)
    friend.comes_to_the_door(GUEST)
    friend.tap("come_in")
    host.sees(GUEST)
    host.tap("start_book")
    friend.wait_until(lambda: friend.place() == "reading", 8, "the book begins for both")
    friend.tap("label.stop_for_me")
    friend.wait_until(lambda: friend.place() == "paused", why="the other stops, and does not come to the end")
    host.wait_until(lambda: host.place() == "ended", 25, "the night's end")

    # The end that a club has stays first: somebody may wait to talk.
    host.sees(of_night(host.word("the_end")[0], host.words))
    hand, (one, two, three) = Hand(host.page, together.code, together.night), together.night.cards()
    together.clean()
    hand.press("see")
    hand.sees(of_night(hand.words["finished_night"], words_in(hand.code)))
    hand.turns_the_nights(one, 3, FORGOT)
    hand.turns_the_nights(two, 3, REMEMBERED)
    hand.sees(three.question[together.code])
    together.clean()
    host.page.wait_for_timeout(850)  # a button that has just come takes no press at first
    host.button("label.back").click()
    host.tap("enough_today")
    host.wait_until(lambda: host.place() == "door", why="enough for today leads to the door")

    hand = together.another_day(1)
    host.button("come_in").wait_for()
    together.clean()
    hand.opens_the_cards(2)
    hand.turns_the_nights(three, 3, REMEMBERED)
    hand.turns_the_nights(one, 3, REMEMBERED)
    hand.is_done(2)
    hand.press("tab_book")
    host.button("come_in").wait_for()
    together.clean()
    told = [json.loads(text) for text in friend.told]
    assert not [one for one in told if one["t"] == "cards"], "the other is told of no card"
    assert not any(one["cards"]["has"] or one["cards"]["today"] for one in told if one["t"] == "state")
