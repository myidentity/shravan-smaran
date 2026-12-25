"""A club that writes, whole, on three phones and in both languages, by the presses of the pages alone: she starts it on the page in the third way and sends the invitation; two
friends open it and take their names; one finishes the night and writes; another sees the letter closed, finishes, reads it in her language with the own words under it, and
writes back; the third leaves the club. The real server and the real pages, with a made-up road into the other language."""

import logging

import pytest

from server.live import Times
from tests.made_call import running
from tests.phone import words_in
from tests.starting_walk import Phone, takes_a_name
from tests.test_walk_leaving import leaves
from tests.test_walk_letters import (
    AGAIN, MOTHER, SAID, SHY, Written, finishes_the_night, it_is_closed_for, leads_to_her_own_book_and_the_light_comes_there, she_reads_them, waits_for_the_page, went, writes,
    writes_back,
)  # fmt: skip
from tests.test_walk_writing import GUEST, HOST, WAITS, _she_starts_it
from tests.walk import Lines
from tests.walk import browser  # noqa: F401
from tests.worker_stand_ins import Sarvam

pytestmark = pytest.mark.browser


@pytest.fixture(params=[("en", "kn", "en"), ("kn", "en", "kn")], ids=["asha-en", "asha-kn"])
def three(request, tmp_path, made_night, browser):  # noqa: F811
    log = Lines()
    logging.getLogger().addHandler(log)
    try:
        with running(tmp_path, made_night, lambda person: Sarvam(), times=Times(count=1.5), make_written=lambda app: Written()) as app:
            club = [words_in(code)["starting"]["sunday_readers"] for code in ("en", "kn")]  # its name stays as she left it, in her language
            phones = [Phone(browser, code, [HOST, GUEST, WAITS, *club, *SAID]) for code in request.param]
            yield app, *phones
            errors = [error for phone in phones for error in phone.errors]
            for phone in phones:
                phone.close()
    finally:
        logging.getLogger().removeHandler(log)
    assert errors == [] and not [line for line in log.lines if any(one in line for one in SAID)], "nobody's words in a log"


def test_from_the_third_way_to_letters_both_ways_and_one_who_leaves(three):
    app, asha, meera, nikhil = three
    invitation = _she_starts_it(app, asha)
    for guest, name in ((meera, GUEST), (nikhil, WAITS)):
        takes_a_name(guest, invitation, name, HOST)
        waits_for_the_page(guest)
    waits_for_the_page(asha)
    first = MOTHER[asha.language]
    finishes_the_night(asha, "write")
    writes(asha, first)
    asha.page.locator(".letter.is-hers", has_text=first).wait_for()
    for closed in (meera, nikhil):
        it_is_closed_for(closed, first)
    leads_to_her_own_book_and_the_light_comes_there(meera, asha)
    she_reads_them(meera)
    writes_back(meera, asha)
    assert asha.page.locator(".letter .reads").all_inner_texts() == [MOTHER[asha.language], AGAIN[asha.language], SHY[asha.language]]
    he_leaves_and_the_others_page_knows(nikhil, asha)
    club = "/c/" + invitation.rsplit("/", 1)[1]
    assert (went(asha), went(meera), went(nikhil)) == (["/club", club, "/", club], [club, "/", club], [club, "/"]), "by the presses alone, and nothing was loaded anew"


def he_leaves_and_the_others_page_knows(nikhil, asha):
    """He has not finished and has written nothing. His name waits at the door again; nobody reads as him."""
    leaves(nikhil)
    asha.press("letters_shut")
    waits_for_the_page(asha)
    asha.wait_until(lambda: [one["in"] for one in asha.state()["page"]["people"] if one["name"] == WAITS] == [False], why="his name waits again, with no browser")
    asha.clean()
