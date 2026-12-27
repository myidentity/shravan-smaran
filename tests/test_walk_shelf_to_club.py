"""From the shelf of clubs into a club, on three phones, by the presses of the pages alone and without a reload: one starts a club that anybody may find, and it stands on the shelf; the second, who knows
nobody, asks in Kannada for one like it, comes along, is asked who she is at a door that names nobody, and both stand on the club's page; the first takes it off, and the third does not find it. The
real server, the real pages and the real asking; only Sarvam is made up, and the guard asks nobody."""

import json
import logging
from dataclasses import replace

import pytest

from server.club import main as make_club
from server.live import Times
from tests.back_key import back_key
from tests.clubs_stand_ins import AtTheClubs
from tests.guard_stand_ins import MadeGuard
from tests.made_call import running
from tests.page_clubs_browser import names, opens_the_sheet, says
from tests.shelf_stand_ins import FIVE, Wire, beside
from tests.starting_walk import Phone
from tests.walk import Lines, browser  # noqa: F401
from tests.worker_stand_ins import Sarvam, purse_in
from worker.written import WrittenAnswers

pytestmark = pytest.mark.browser
ASHA, MEERA, CLUB, FOR = "Asha", "Meera", "Knitters and listeners", "Hear the book, and knit."
WISH = {"kn": "ಹೆಣೆಯುತ್ತಾ ಓದುವವರು ಯಾರಾದರೂ ಇದ್ದಾರಾ", "en": "Somebody who knits while they read"}
WHY = {"kn": "ಇಲ್ಲಿ ಹೆಣೆಯುತ್ತಾ ಪುಸ್ತಕ ಕೇಳುತ್ತಾರೆ.", "en": "They hear the book, and knit."}


class ThreePhones:
    def __init__(self, folder, night, browser):  # noqa: F811
        self.typed, self.wire, self.guard = AtTheClubs(CLUB, whys={CLUB: WHY["kn"]}), Wire({"query: ": beside(*FIVE)}, later=0.05), MadeGuard()
        self.folder, self.night, self.log = folder, night, Lines()
        self.running = running(folder, night, lambda person: Sarvam(), times=Times(count=1.0), make_written=self._written)
        self.phones = [Phone(browser, code, [ASHA, MEERA, CLUB, FOR, *WISH.values()]) for code in ("en", "kn", "en")]

    def _written(self, app):
        made = WrittenAnswers(db_path=self.folder / "club.db", night=self.night, client=self.typed, purse=purse_in(self.folder), limits=replace(app.limits), clock=app.clock, way=self.wire.way())
        made.guard = self.guard
        return made

    def __enter__(self):
        logging.getLogger().addHandler(self.log)
        self.app = self.running.__enter__()
        assert make_club(["--ours", "--db", str(self.folder / "club.db")], night=self.night) == 0
        return self

    def __exit__(self, *_):
        for phone in self.phones:
            phone.close()
        logging.getLogger().removeHandler(self.log)
        self.running.__exit__(None, None, None)


@pytest.fixture
def three(tmp_path, made_night, browser):  # noqa: F811
    with ThreePhones(tmp_path, made_night, browser) as walked:
        yield walked


def test_one_starts_a_club_the_second_finds_it_and_comes_in_and_once_it_is_taken_off_the_third_does_not(three):
    asha, meera, third = three.phones
    link = starts_it(three.app, asha)
    assert {text for texts, _ in three.guard.looks for text in texts} == {CLUB, FOR}, "the guard has read both before anybody else"
    finds_it_and_goes_to_its_door(three, meera, link)
    goes_back_to_the_shelf_and_comes_again(three, meera, link)
    both_stand_on_its_page(asha, meera)
    takes_it_off(asha)
    does_not_find_it(three, third, link)
    assert (asha.loaded, third.loaded) == (["/club", link], ["/club"]) and meera.loaded == ["/club", link, "/club", link], "by the presses alone, and nothing was loaded anew"
    assert [phone.errors for phone in three.phones] == [[], [], []]
    assert not [line for line in three.log.lines if any(one in line for one in (ASHA, MEERA, CLUB, FOR, *WISH.values()))]


def on_the_shelf(phone, app):
    phone.open(f"{app.address}/club")
    phone.page.locator(".its-club").first.wait_for()


def starts_it(app, asha):
    on_the_shelf(asha, app)
    asha.tap("start_own")
    asha.press("way", "letters")
    asha.tap("next")
    asha.page.fill("#her-name", ASHA)
    asha.press("our_name")
    asha.page.fill("#our-name", CLUB)
    asha.press("name_done")
    asha.press("anybody_finds")
    asha.page.fill("#what-for", FOR)
    asha.press("start_the_club")
    asha.at_the_clubs_page()
    club = asha.state()["club"]
    assert (club["name"], club["door"], club["about"]) == (CLUB, "open", FOR)
    return asha.loaded[-1]


def finds_it_and_goes_to_its_door(three, meera, link):
    on_the_shelf(meera, three.app)
    assert CLUB in names(meera.page) and len(names(meera.page)) == 5
    says(meera.page, WISH["kn"])
    meera.page.locator(".three-of-them").wait_for()
    assert names(meera.page) == [CLUB] and WHY["kn"] in meera.page.locator(".three-of-them").inner_text()
    comes_along(meera, link)
    assert ASHA not in "\n".join(meera.told) and ASHA not in meera.shown[1], "nobody is named to her"


def comes_along(meera, link):
    opens_the_sheet(meera.page, meera.page.locator(".its-club", has_text=CLUB).get_attribute("data-value"))
    if len(meera.loaded) == 1:
        assert link not in "\n".join(meera.told), "not before she presses"
    meera.press("come_along")
    meera.page.locator("main.open-door").wait_for()
    assert meera.heading() == CLUB and meera.words["clubs"]["anybody_reads"] in meera.shown[1] and FOR in meera.shown[1]
    meera.clean()


def goes_back_to_the_shelf_and_comes_again(three, meera, link):
    """The phone's own key does what the press on the door does."""
    back_key(meera.page)
    meera.page.locator(".its-club").first.wait_for()
    assert len(names(meera.page)) == 5
    comes_along(meera, link)
    meera.page.fill("#name", MEERA)
    meera.says_this_is_me()


def both_stand_on_its_page(asha, meera):
    meera.at_the_clubs_page()
    asha.wait_until(lambda: list(asha.others()) == [MEERA], why="told on the open page")
    meera.wait_until(lambda: list(meera.others()) == [ASHA], why="now that she is in it")
    assert meera.page.locator(".its-door").count() == 0 and meera.state()["page"].get("doors") is None
    meera.clean()
    asha.clean()


def takes_it_off(asha):
    asha.page.locator(".its-door").click()
    asha.page.locator("main.who-finds").wait_for()
    asha.press("take_off")
    asha.wait_until(lambda: asha.state()["club"]["door"] == "off", why="taken off")
    asha.clean()


def does_not_find_it(three, third, link):
    on_the_shelf(third, three.app)
    assert CLUB not in names(third.page) and len(names(third.page)) == 4
    three.typed.whys[CLUB] = WHY["en"]
    says(third.page, WISH["en"])
    third.page.locator("[data-press=ask_anew]").wait_for()
    assert CLUB not in json.dumps(three.typed.given, ensure_ascii=False) and CLUB not in "\n".join(third.told) and link not in "\n".join(third.told)
    assert third.words["clubs"]["nothing"][0] in " ".join(third.shown[1].split())
