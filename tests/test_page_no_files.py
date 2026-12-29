"""When the page's files do not come, one sentence that stands in the page itself says so after a few seconds, in the phone's language, with one press that asks for them again. As soon as the
page can draw itself the sentence is gone. And where the files are there and the server's line never answers, the empty first screen says that too."""

import re

import pytest

from tests.page_browser import PHONE, browser, live, until, wait_for  # noqa: F401
from tests.page_club_screens import stands
from tests.page_server import LINK, PAGE
from tests.page_starting_browser import StartingServer
from tests.phone import words_in

WAITS = 6000  # milliseconds
SAYS = {"en": ("No connection just now.", "Try again"), "kn": ("ಈಗ ಸಂಪರ್ಕ ಇಲ್ಲ.", "ಮತ್ತೆ ಪ್ರಯತ್ನಿಸಿ"), "hi": ("अभी कनेक्शन नहीं है।", "फिर कोशिश कीजिए")}
ADDRESSES = {"alone.html": "/", "club.html": "/club", "together.html": f"/c/{LINK}"}
BLOCK = re.compile(r"<!-- When the files.*?<!-- the files -->|<section id=\"no-files\".*?</section>", re.DOTALL)
FONTS = re.compile(r"https://fonts\.")
everywhere = pytest.mark.parametrize("address", ADDRESSES.values())


def test_the_same_words_stand_in_all_three_pages_and_are_those_of_the_app():
    """No file can be shared here: it might be the one that does not come."""
    held = [BLOCK.findall((PAGE / name).read_text(encoding="utf-8")) for name in ADDRESSES]
    assert len(held[0]) == 2 and held[0] == held[1] == held[2]
    for code, (sentence, press) in SAYS.items():
        words = words_in(code)
        assert (words["kept"]["no_connection"], words["cards"]["try_again"]) == (sentence, press)
        assert f'<p lang="{code}">{sentence}</p>' in held[0][1] and f">{press}</button>" in held[0][1]


class Server(StartingServer):
    def _more_addresses(self, app):
        super()._more_addresses(app)
        app.router.add_get("/", self._her_book)

    async def _her_book(self, _):
        return self.a_page("alone.html")


@pytest.fixture
def server(tmp_path):
    made = Server(tmp_path)
    yield made
    made.stop()


@pytest.fixture
def opens(browser, server):  # noqa: F811
    """opens(address, lost=...) opens a page of which the addresses in `lost` never come; `page.back()` lets them come."""
    contexts = []

    def open_page(address, lost=None, code="en", how="abort"):
        context = browser.new_context(viewport={"width": PHONE[0], "height": PHONE[1]}, locale=f"{code}-IN", has_touch=True, is_mobile=True)
        contexts.append(context)
        context.route(FONTS, lambda route: route.abort())
        page = context.new_page()
        page.set_default_timeout(5000)
        page.problems, page.lost = [], lost is not None
        page.on("pageerror", lambda problem: page.problems.append(str(problem)))
        if lost:
            page.route(lost, lambda route: route.fallback() if not page.lost else route.abort() if how == "abort" else None)
        page.goto(server.address + address, wait_until="commit")
        page.locator("#app").wait_for(state="attached")
        return page

    yield open_page
    for context in contexts:
        context.close()


def shown(page):
    """Everything that can be read on the screen."""
    return [line for line in page.evaluate("document.body.innerText").split("\n") if line.strip()]


@pytest.mark.browser
@everywhere
@pytest.mark.parametrize("code", ["en", "kn", "hi"])
def test_without_the_programs_it_says_so_in_one_language_and_the_press_asks_again(server, opens, address, code):
    server.speaks(code)
    page = opens(address, lost="**/page/js/**", code=code)
    page.wait_for_timeout(WAITS - 2500)
    assert shown(page) == [], "not at once: they may only be slow"
    page.wait_for_selector("#no-files button")
    assert shown(page) == list(SAYS[code]) and page.evaluate("document.documentElement.lang") == code
    assert page.locator("#no-files [lang]").evaluate_all("all => all.map((one) => one.lang)") == [code] * 2
    box = page.locator("#no-files button").bounding_box()
    assert box["height"] >= 48 and box["x"] >= 0 and box["x"] + box["width"] <= PHONE[0]
    page.lost = False
    page.locator("#no-files button").click()
    page.wait_for_selector("main.phone")
    assert page.locator("#no-files").count() == 0 and page.problems == []


@pytest.mark.browser
def test_a_phone_in_a_language_that_is_not_offered_is_told_so_in_english(opens):
    page = opens("/", lost="**/page/js/**", code="hi")
    page.wait_for_selector("#no-files button", timeout=WAITS + 2000)
    assert shown(page) == list(SAYS["en"])


@pytest.mark.browser
def test_a_style_that_never_comes_does_not_keep_it_from_being_seen(opens):
    """A browser paints nothing while a style is on its way: the screen would stay white."""
    page = opens("/", lost="**/page/**", how="hangs")
    page.wait_for_selector("#no-files button", timeout=WAITS + 2000)
    painted = "new Promise((done) => { requestAnimationFrame(() => done(true)); setTimeout(done, 1500, false); })"
    assert page.evaluate(painted) is True


@pytest.mark.browser
def test_styles_and_programs_that_come_late_make_the_page_as_it_should_be(opens):
    held = []
    page = opens("/")
    page.route("**/page/**", lambda route: route.continue_() if held is None else held.append(route))
    page.reload(wait_until="commit")
    page.wait_for_selector("#no-files button", timeout=WAITS + 2000)
    late, held = held, None
    for route in late:
        route.continue_()
    page.wait_for_selector("main.phone")
    assert page.locator("#no-files").count() == 0
    until(page, "[...document.querySelectorAll('link[rel=stylesheet]')].filter((one) => one.href.includes('/page/css/')).every((one) => one.sheet && one.media !== 'none')")
    assert page.locator("main.phone button").first.evaluate("(one) => getComputedStyle(one).fontFamily") != "Arial"


@pytest.mark.browser
def test_without_the_words_it_says_so_and_goes_by_itself_when_they_come(opens):
    page = opens("/", lost="**/page/words/**")
    page.wait_for_selector("#no-files button", timeout=WAITS + 2000)
    page.lost = False
    page.wait_for_selector("main.phone")
    assert page.locator("#no-files").count() == 0


@pytest.mark.browser
@everywhere
def test_it_is_never_seen_where_the_files_are_there(server, opens, address):
    page = opens(address)
    page.wait_for_selector("main.phone")
    assert page.locator("#no-files").count() == 0
    page.wait_for_timeout(WAITS + 500)
    assert page.locator("#no-files").count() == 0 and page.problems == []


@pytest.mark.browser
def test_whoever_started_the_club_keeps_the_key_of_the_address(server, opens):
    """The page takes it out of the address when it runs; it has not run, and asking again must not lose it."""
    stands(server, "en", started=True)
    page = opens(f"/c/{LINK}#her-own-key", lost="**/page/js/**")
    page.wait_for_selector("#no-files button", timeout=WAITS + 2000)
    page.lost = False
    page.locator("#no-files button").click()
    page.wait_for_selector("main.phone")
    wait_for(page, lambda: server.said("hello"))
    assert server.said("hello")[0]["inviter"] == "her-own-key" and "#" not in page.url


@pytest.mark.browser
@everywhere
@pytest.mark.parametrize("code", ["en", "kn"])
def test_a_first_screen_that_waits_for_the_server_says_that_the_connection_is_looked_for(server, opens, address, code):
    """The files are there, and the line never answers: before, only the arrow stood there for 25 seconds."""
    server.open = False
    page = opens(address, code=code)
    page.wait_for_selector("main.phone")
    page.wait_for_timeout(WAITS - 2500)
    assert page.locator(".seeking, .notice:not(:empty)").count() == 0
    page.get_by_text(words_in(code)["alone"]["searching"]).first.wait_for()
    server.open = True
    page.get_by_text(words_in(code)["alone"]["searching"]).first.wait_for(state="detached", timeout=8000)


@pytest.mark.browser
def test_after_the_first_word_a_silence_is_as_long_as_before(server, opens):
    """The server says something every ten seconds only: seven quiet ones mean nothing."""
    page = opens("/club")
    page.wait_for_selector("[data-press=join_now]")
    page.wait_for_timeout(WAITS + 1500)
    live(page)
    assert page.get_by_text(words_in("en")["alone"]["searching"]).count() == 0
