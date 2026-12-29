"""Two people of a club that writes, on two phones, in each language once as who started it, from one address to the other by the presses of the page alone: one finishes the night
and writes, the other sees it closed, finishes, reads it in her language with the own words under it, and writes back; one of the letters is taken back. The real server and the
real page, with a made-up road into the other language."""

import asyncio
import json
import logging

import pytest

from server.live import Times
from tests.made_call import running
from tests.made_night import FIRST
from tests.made_written import MadeWritten
from tests.server_letters import Put
from tests.starting_walk import Phone
from tests.walk import Lines
from tests.walk import browser  # noqa: F401
from tests.worker_stand_ins import Sarvam

pytestmark = pytest.mark.browser
ASHA, MEERA, CLUB = "Asha", "Meera", "Sunday readers"
MOTHER = {"en": "My mother was just like this too.", "kn": "ನನ್ನ ಅಮ್ಮನೂ ಹೀಗೆಯೇ ಇದ್ದರು."}
SHY = {"en": "I would have been too shy as well.", "kn": "ನನಗೂ ನಾಚಿಕೆ ಆಗುತ್ತಿತ್ತು."}
AGAIN = {"en": "I read it twice.", "kn": "ನಾನು ಎರಡು ಸಲ ಓದಿದೆ."}
SAID = [text for one in (MOTHER, SHY, AGAIN) for text in one.values()]


class Road:
    """Every letter comes a moment later, as the real ones do."""

    async def put(self, words, source, target, friends, payer):
        await asyncio.sleep(0.4)
        return Put(next(one[target] for one in (MOTHER, SHY, AGAIN) if one[source] == words), True, False)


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


def test_two_who_read_apart_and_write(two):
    address, asha, meera = two
    link = starts_it(asha, address)
    waits_for_the_page(asha)
    assert asha.heading() == asha.words["letters"]["finish_first"]
    asha.clean()
    meera.open(link)
    meera.page.locator('button[data-press="i_am"]', has_text=MEERA).click()
    meera.press("be")
    waits_for_the_page(meera)
    first = MOTHER[asha.language]
    finishes_the_night(asha, "write")
    writes(asha, first)
    asha.page.locator(".letter.is-hers", has_text=first).wait_for()
    asha.clean()
    it_is_closed_for(meera, first)
    leads_to_her_own_book_and_the_light_comes_there(meera, asha)
    she_reads_them(meera)
    writes_back(meera, asha)
    one_is_taken_back(asha, meera)
    club = "/c/" + link.rsplit("/", 1)[1]
    assert (went(asha), went(meera)) == (["/club", club, "/", club], [club, "/", club]), "by the presses alone, and nothing was loaded anew"


def went(phone):
    """The addresses, one after the other; what stands after # is taken out by the page itself."""
    pages = [address.split("#")[0] for address in phone.loaded]
    return [page for k, page in enumerate(pages) if k == 0 or page != pages[k - 1]]


STARTS = """([address, wanted]) => new Promise((resolve) => {
  const line = new WebSocket(address);
  let secret = null;
  line.onopen = () => { line.send(JSON.stringify({ t: "hello", n: 1, evening: true, page: "a".repeat(32), fresh: true })); };
  line.onmessage = ({ data }) => {
    const told = JSON.parse(data);
    if (told.t === "visit") line.send(JSON.stringify({ t: "start_club", n: 2, ...wanted }));
    if (told.t === "who") secret = told.secret;
    if (told.t === "started") resolve([secret, told.link]);
  };
})"""


def starts_it(asha, address):
    """As the page where a club is started does (`page/js/starting/`, which has walks of its own). Then she opens her club's page."""
    asha.open(f"{address}/club")
    wanted = {"code": asha.language, "kind": "letters", "name": CLUB, "her": {"name": ASHA, "colour": 0}, "friends": [{"name": MEERA, "colour": 1}], "hour": None}
    secret, link = asha.ask_js(STARTS, [f"{address.replace('http', 'ws')}/ws", wanted])
    asha.ask_js("([link, secret]) => { for (const place of [link, '/']) localStorage.setItem(`club:${place}`, JSON.stringify({ secret })); }", [link, secret])
    asha.open(f"{address}/c/{link}")
    return f"{address}/c/{link}"


def waits_for_the_page(phone):
    phone.page.locator("main.writes").wait_for(timeout=5000)


def finishes_the_night(phone, word):
    """Read to her, from "Read Night One" on the club's page to the night's end, and from there to the letters."""
    phone.press("read_on")
    hears_it_to_its_end(phone)
    assert phone.page.locator("[data-press=to_letters]").inner_text() == phone.words["letters"][word]
    phone.clean()
    phone.press("to_letters")


def hears_it_to_its_end(phone):
    """Milestone Two is here, and the book would go on into it: she stops it at the end, where the way to the letters is the main press."""
    phone.is_in_the_book()
    phone.page.locator(".the-turn").wait_for(timeout=25_000)
    phone.press("pause")
    phone.page.locator(".the-end .main[data-press=to_letters]").wait_for()


def writes(phone, words):
    phone.page.locator("#letter").wait_for()
    phone.page.fill("#letter", words)
    phone.press("letter_send")


def it_is_closed_for(phone, words):
    says = phone.words["letters"]["wrote"]["one"].format(a=ASHA)
    phone.wait_until(lambda: phone.heading() == says, why="told on the open page")
    assert phone.page.locator(".hang-letters .envelope:not(.is-open)").count() == 1
    phone.clean()
    assert not [text for text in phone.told if any(one in json.loads(text).get("words", "") or one in text for one in (words, words.encode("unicode_escape").decode()))]


def leads_to_her_own_book_and_the_light_comes_there(meera, asha):
    meera.press("read_on")
    meera.is_in_the_book()
    meera.wait_until(lambda: meera.state()["you"]["furthest"] >= FIRST, why="the first line is heard")
    meera.press("leave")
    meera.page.locator(".tabs").wait_for()
    assert meera.state()["club_light"] is False, "she has just had the club's page"
    asha.press("write")
    writes(asha, AGAIN[asha.language])
    meera.page.locator(".tabs [data-press=club] .due").wait_for()
    meera.clean()
    meera.press("go_on")
    hears_it_to_its_end(meera)
    assert meera.page.locator("[data-press=to_letters]").inner_text() == meera.words["letters"]["see_theirs"]
    meera.press("to_letters")


def she_reads_them(meera):
    first = meera.page.locator(".letter").first
    first.locator(".as-written").wait_for()
    other = "kn" if meera.language == "en" else "en"
    assert (first.locator(".reads").inner_text(), first.locator(".as-written .own").inner_text()) == (MOTHER[meera.language], MOTHER[other])
    assert meera.page.locator(".letter").count() == 2
    meera.clean()


def writes_back(meera, asha):
    meera.press("write", 1)
    writes(meera, SHY[meera.language])
    asha.page.locator(".letter .as-written .own", has_text=SHY[meera.language]).wait_for()
    assert asha.page.locator(".letter .reads").all_inner_texts() == [MOTHER[asha.language], AGAIN[asha.language], SHY[asha.language]]


def one_is_taken_back(asha, meera):
    asha.page.wait_for_timeout(850)
    asha.page.locator(".letter", has_text=AGAIN[asha.language]).locator("[data-press=take_back]").click()
    asha.press("take_back_sure")
    for phone in (asha, meera):
        phone.wait_until(lambda phone=phone: phone.page.locator(".letter").count() == 2, why="gone from both pages")
        assert AGAIN[phone.language] not in phone.shown[1]
    meera.press("letters_shut")
    waits_for_the_page(meera)
