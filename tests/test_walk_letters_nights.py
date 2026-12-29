"""Two people of a club that writes, through both nights, on two phones, in each language once as who started it, by the presses of the page alone: she reads Night One and writes, begins Night Two from
the club's page and writes after that too. Her friend, who has finished Night One only, sees that somebody has written after Night Two and no word of it, reads Night Two, and opens it in the
other language. The real server and the real page, with a made-up road into the other language."""

import asyncio
import json
import logging

import pytest

from server.live import Times
from tests.made_call import running
from tests.made_night import LAST, TWO_LAST
from tests.made_written import MadeWritten
from tests.server_letters import Put
from tests.starting_walk import Phone
from tests.test_walk_letters import ASHA, CLUB, MEERA, starts_it, waits_for_the_page, went, writes
from tests.walk import Lines
from tests.walk import browser  # noqa: F401
from tests.worker_stand_ins import Sarvam

pytestmark = pytest.mark.browser
KEY = {"en": "I laughed about the key.", "kn": "ಕೀಲಿಯ ವಿಷಯಕ್ಕೆ ನಕ್ಕೆ."}
LAMP = {"en": "That lamp frightened me.", "kn": "ಆ ದೀಪ ನೋಡಿ ಹೆದರಿದೆ."}
SAID = [text for one in (KEY, LAMP) for text in one.values()]


class Road:
    async def put(self, words, source, target, friends, payer):
        await asyncio.sleep(0.4)
        return Put(next(one[target] for one in (KEY, LAMP) if one[source] == words), True, False)


class Written(MadeWritten):
    letters = Road()


@pytest.fixture(params=[("en", "kn"), ("kn", "en")], ids=["asha-en", "asha-kn"])
def two(request, tmp_path, made_night, browser):  # noqa: F811
    log = Lines()
    logging.getLogger().addHandler(log)
    try:
        with running(tmp_path, made_night, lambda person: Sarvam(), times=Times(count=1.5), make_written=lambda app: Written()) as app:
            phones = [Phone(browser, code, [ASHA, MEERA, CLUB, *SAID]) for code in request.param]
            yield app.address, *phones
            errors = [error for phone in phones for error in phone.errors]
            for phone in phones:
                phone.close()
    finally:
        logging.getLogger().removeHandler(log)
    assert errors == [] and not [line for line in log.lines if any(one in line for one in SAID)], "nobody's words in a log"


def test_a_club_that_writes_goes_through_both_nights(two):
    address, asha, meera = two
    link = starts_it(asha, address)
    waits_for_the_page(asha)
    meera.open(link)
    meera.page.locator('button[data-press="i_am"]', has_text=MEERA).click()
    meera.press("be")
    waits_for_the_page(meera)

    reads_night_one(asha, "write")
    writes(asha, KEY[asha.language])
    of_the_night(asha, 1)
    reads_night_one(meera, "see_theirs")
    meera.page.locator(".letter .reads", has_text=KEY[meera.language]).wait_for()
    of_the_night(meera, 1)
    meera.press("letters_shut")

    begins_night_two(asha, "main")
    goes_to_the_letters(asha, "write", TWO_LAST)
    of_the_night(asha, 2)
    nothing_of_it_is_said_to(meera)
    writes(asha, LAMP[asha.language])
    asha.page.locator(".letter.is-hers", has_text=LAMP[asha.language]).wait_for()
    asha.clean()
    it_is_closed_for(meera)

    begins_night_two(meera, "plain")
    goes_to_the_letters(meera, "see_theirs", TWO_LAST)
    she_reads_it_in_her_language(meera)
    each_night_has_its_own(meera)
    club = "/c/" + link.rsplit("/", 1)[1]
    assert (went(asha), went(meera)) == (["/club", club, "/", club, "/", club], [club, "/", club, "/", club]), "by the presses alone, and nothing was loaded anew"


def night(phone, number):
    return phone.words["alone"]["nights"][number - 1]


def of_the_night(phone, number):
    """The letters, or the field, of this night stand on the screen."""
    phone.page.locator(".where").wait_for()
    assert phone.page.locator(".where").inner_text() == phone.words["letters"]["after_night"].format(night=night(phone, number))


def reads_night_one(phone, word):
    phone.press("read_on")
    phone.is_in_the_book()
    goes_to_the_letters(phone, word, LAST)


def goes_to_the_letters(phone, word, last):
    """The night is read to her to its end. After Night One the book would go on by itself, and she stops it there; after the newest one its own cards come first."""
    if last == LAST:
        phone.page.locator(".the-turn").wait_for(timeout=30_000)
        phone.press("pause")
    else:
        phone.page.locator("[data-press=back_to_it]").wait_for(timeout=30_000)
        phone.press("back_to_it")
    phone.page.locator(".the-end").wait_for()
    assert phone.state()["you"]["furthest"] == last
    press = phone.page.locator("[data-press=to_letters]")
    press.wait_for()
    assert press.inner_text() == phone.words["letters"][word]
    phone.clean()
    phone.press("to_letters")


def begins_night_two(phone, kind):
    """From the club's page: the main press for who has written, beside the letters for who has not."""
    if phone.page.locator("[data-press=letters_shut]").count():
        phone.press("letters_shut")
    waits_for_the_page(phone)
    press = phone.page.locator(f"button.{kind}[data-press=read_on]")
    press.wait_for()
    assert press.inner_text() == phone.words["club_page"]["begin_night"].format(night=night(phone, 2))
    phone.clean()
    phone.press("read_on")
    phone.is_in_the_book()
    phone.wait_until(lambda: phone.state()["you"]["line"] > LAST, 15, why="on the way to Milestone Two")


def nothing_of_it_is_said_to(meera):
    """She has the club's page open while her friend reads Night Two: it says that he does, and of letters after it nothing, for there are none."""
    waits_for_the_page(meera)
    meera.wait_until(lambda: meera.state()["page"]["people"][0]["night"] == 2, why="how far her friend is")
    assert [row["night"] for row in meera.state()["page"]["nights"]] == [1]


def it_is_closed_for(meera):
    meera.page.locator(".of-nights.named h2", has_text=meera.words["letters"]["after_night"].format(night=meera.words["alone"]["moons"][1])).wait_for()
    assert meera.heading() == meera.words["letters"]["wrote"]["one"].format(a=ASHA)
    first = meera.page.locator(".of-nights > li").first
    assert first.locator(".envelope:not(.is-open)").count() == 1 and first.locator(".is-open").count() == 0
    said = [*LAMP.values(), *(text.encode("unicode_escape").decode() for text in LAMP.values())]
    assert not [text for text in meera.told if any(one in text or one in json.loads(text).get("words", "") for one in said)], "no word of it has come to her phone"
    meera.clean()


def she_reads_it_in_her_language(meera):
    of_the_night(meera, 2)
    letter = meera.page.locator(".letter")
    letter.locator(".as-written").wait_for()
    other = "kn" if meera.language == "en" else "en"
    assert letter.count() == 1 and (letter.locator(".reads").inner_text(), letter.locator(".as-written .own").inner_text()) == (LAMP[meera.language], LAMP[other])
    meera.clean()


def each_night_has_its_own(meera):
    meera.press("letters_shut")
    waits_for_the_page(meera)
    meera.press("letters", 1)
    of_the_night(meera, 1)
    assert meera.page.locator(".letter .reads").all_inner_texts() == [KEY[meera.language]]
