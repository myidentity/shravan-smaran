"""Somebody who reads Hindi, from the first screen into a club of her own and back, by the presses of the page alone: the shelf of clubs, a club started there, her book read to its end, a letter written, and
one read that was written in English. The real server and the real page, with the options with which Hindi is let into the clubs and nowhere else where people meet, and a made-up road between the languages.
No reader of Hindi has read it."""

import asyncio
import logging

import pytest

from server.club import main as make_club
from server.limits import Limits
from server.live import Times
from tests.made_call import running
from tests.made_hindi import opened, with_hindi
from tests.made_night import night_in
from tests.made_written import MadeWritten
from tests.server_letters import Put
from tests.starting_walk import Phone, takes_a_name
from tests.test_walk_letters import hears_it_to_its_end, waits_for_the_page, went, writes
from tests.walk import Lines
from tests.walk import browser  # noqa: F401
from tests.worker_stand_ins import Sarvam

pytestmark = pytest.mark.browser
ASHA, MEERA, CLUB = "आशा", "Meera", "रविवार के पाठक"
MOTHER = {"hi": "मेरी माँ भी बिल्कुल ऐसी ही थीं।", "en": "My mother was just like this too."}
SHY = {"hi": "मुझे भी शर्म आती।", "en": "I would have been too shy as well."}
SAID = [text for one in (MOTHER, SHY) for text in one.values()]
LIMITS = Limits(languages="en,kn,hi", languages_of_clubs="en,kn,hi")


class Road:
    async def put(self, words, source, target, friends, payer):
        await asyncio.sleep(0.4)
        return Put(next(one[target] for one in (MOTHER, SHY) if one[source] == words), True, False)


class Written(MadeWritten):
    letters = Road()


@pytest.fixture
def two(tmp_path, browser):  # noqa: F811
    log = Lines()
    logging.getLogger().addHandler(log)
    book = night_in(tmp_path / "book")
    night = opened(book, with_hindi(tmp_path, book))
    try:
        with running(tmp_path, night, lambda person: Sarvam(), times=Times(count=1.5), limits=LIMITS, make_written=lambda app: Written()) as app:
            assert make_club(["--ours", "--db", str(tmp_path / "club.db")], night=night) == 0
            phones = [Phone(browser, code, [ASHA, MEERA, CLUB, *SAID]) for code in ("hi", "en")]
            yield app.address, *phones
            errors = [error for phone in phones for error in phone.errors]
            for phone in phones:
                phone.close()
    finally:
        logging.getLogger().removeHandler(log)
    assert errors == [] and not [line for line in log.lines if any(one in line for one in SAID)], "nobody's words in a log"


def test_from_the_first_screen_into_a_club_that_writes_and_back(two):
    address, asha, meera = two
    asha.open(f"{address}/")
    asha.page.locator("[data-press=begin]").first.wait_for()
    asha.clean()
    asha.press("club")
    the_shelf_has_clubs_that_write_and_nothing_else(asha)
    invitation = she_starts_one(asha, address)
    reads_to_its_end_and_writes(asha, MOTHER["hi"], "write")
    a_friend_reads_it_in_english_and_writes_back(meera, invitation)
    she_reads_what_came(asha)
    asha.press("letters_shut")
    waits_for_the_page(asha)
    asha.clean()
    asha.tap_place("tab_book")
    asha.page.locator("[data-press=to_her_club], [data-press=go_on], [data-press=begin]").first.wait_for()
    asha.clean()
    club = "/c/" + invitation.rsplit("/", 1)[1]
    assert went(asha) == ["/", "/club", club, "/", club, "/"], "by the presses alone, and nothing was loaded anew"


def the_shelf_has_clubs_that_write_and_nothing_else(asha):
    asha.page.locator(".its-club").first.wait_for()
    ours, way = asha.words["clubs"]["ours"], asha.words["starting"]["ways"]["letters"][0]
    assert asha.page.locator(".its-club .club-name").all_inner_texts() == [ours[one]["name"] for one in ("each", "slow", "kannada", "mothers")]
    assert asha.page.locator(".in-its-way").all_inner_texts() == [way] * 4 and asha.page.locator(".the-evening, [data-press=join_now]").count() == 0
    asha.clean()


def she_starts_one(asha, address):
    asha.press("start_a_club")
    assert asha.page.locator("[data-press=way]").count() == 1
    asha.clean()
    asha.press("next")
    asha.press("add_name")
    asha.page.keyboard.insert_text(MEERA)
    asha.page.keyboard.press("Enter")
    asha.press("name_done")
    asha.page.fill("#her-name", ASHA)
    asha.clean()
    asha.press("invite")
    asha.page.locator(".to-copy").wait_for()
    asha.clean()
    asha.press("copy")
    asha.page.locator(".notice", has_text=asha.word("copied")).wait_for()
    said, invitation = asha.copied()
    assert said == asha.word("invitation", name=ASHA, club=CLUB) and invitation.startswith(f"{address}/c/")
    asha.press("to_our_club")
    waits_for_the_page(asha)
    assert asha.state()["club"]["kind"] == "letters" and asha.heading() == asha.words["letters"]["finish_first"]
    asha.clean()
    return invitation


def reads_to_its_end_and_writes(phone, words, says):
    phone.press("read_on")
    hears_it_to_its_end(phone)
    assert phone.page.locator("[data-press=to_letters]").inner_text() == phone.words["letters"][says]
    phone.clean()
    phone.press("to_letters")
    if says != "write":
        return
    phone.page.locator("#letter").wait_for()
    phone.clean()
    writes(phone, words)
    phone.page.locator(".letter.is-hers", has_text=words).wait_for()
    phone.clean()


def a_friend_reads_it_in_english_and_writes_back(meera, invitation):
    takes_a_name(meera, invitation, MEERA, ASHA)
    waits_for_the_page(meera)
    reads_to_its_end_and_writes(meera, None, "see_theirs")
    letter = meera.page.locator(".letter").first
    letter.locator(".as-written").wait_for()
    assert (letter.locator(".reads").inner_text(), letter.locator(".as-written .own").inner_text()) == (MOTHER["en"], MOTHER["hi"])
    meera.press("write", 1)
    writes(meera, SHY["en"])


def she_reads_what_came(asha):
    letter = asha.page.locator(".letter", has_text=SHY["en"])
    letter.locator(".as-written").wait_for()
    assert (letter.locator(".reads").inner_text(), letter.locator(".as-written .own").inner_text()) == (SHY["hi"], SHY["en"])
    asha.clean()
