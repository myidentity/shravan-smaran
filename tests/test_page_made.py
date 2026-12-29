"""A page that was made by other files than the server has now loads itself anew: once for a word, and not while it is used. All three pages."""

import pytest

from server.club import main as make_club
from server.live import Times
from tests.made_call import running
from tests.page_alone_browser import alone, asks_aloud, browser, opens, tap  # noqa: F401
from tests.page_browser import opener
from tests.page_club_screens import stands
from tests.page_server import FIRST, a_night
from tests.page_starting_browser import StartingServer
from tests.page_together_browser import TogetherServer, friend
from tests.starting_walk import Phone
from tests.worker_stand_ins import Sarvam

pytestmark = pytest.mark.browser
QUIET = 2600  # milliseconds: more than a page needs to see that nothing is going on, and to come again


def loads(page):
    """Counts from now on how often the page is loaded."""
    page.loaded = []
    page.on("domcontentloaded", lambda _: page.loaded.append(page.url))
    return page


def told(server, page, word="new"):
    server.say({"t": "made", "word": word})
    page.wait_for_timeout(QUIET)
    return len(page.loaded)


@pytest.fixture
def opened(browser, tmp_path):  # noqa: F811
    """opened(server class, path) gives (the server, what opens its page)."""
    made = []

    def make(kind, path):
        server, contexts = kind(tmp_path), []
        made.append((server, contexts))
        return server, opener(browser, server, contexts, path=path)

    yield make
    problems = [problem for _, contexts in made for context in contexts for page in context.pages for problem in page.problems]
    for server, contexts in made:
        for context in contexts:
            context.close()
        server.stop()
    assert problems == []


@pytest.fixture
def at_its_page(opened):
    server, phone = opened(TogetherServer, "/c/k7Qm2x")
    stands(server, "en")
    return server, loads(phone(wait="main.our-club"))


@pytest.fixture
def starting(opened):
    server, phone = opened(StartingServer, "/club")
    return server, loads(phone(wait='button[data-press="start_a_club"]'))


@pytest.fixture
def her_own(alone, opens):  # noqa: F811
    """At `/`, the book begun."""
    alone.read(a_night(lines=60))
    alone.be(line=FIRST + 3)
    return alone, loads(opens())


PAGES = pytest.mark.parametrize("which", ["at_its_page", "starting", "her_own"])


# Once


@PAGES
def test_each_page_loads_itself_anew_when_the_word_is_another_and_never_twice_for_one_word(request, which):
    server, page = request.getfixturevalue(which)
    assert told(server, page) == 1, "this page has no word of its own: it counts as another one"
    assert told(server, page) == 1, "the same word again"
    server.drop()
    page.wait_for_timeout(1200)
    assert told(server, page) == 1, "and on a new line"
    assert told(server, page, "newer") == 2
    assert told(server, page) == 2 == told(server, page, "newer"), "two servers that take turns do not send it round and round"


@PAGES
def test_a_page_of_these_very_files_stays(request, which):
    server, page = request.getfixturevalue(which)
    page.evaluate("document.documentElement.dataset.made = 'new'")
    assert told(server, page) == 0


def test_where_nothing_can_be_remembered_it_stays_as_it_is(at_its_page):
    server, page = at_its_page
    page.evaluate("void (Storage.prototype.setItem = () => { throw new DOMException('full', 'QuotaExceededError'); })")
    assert told(server, page) == 0


OLDER = """() => document.addEventListener("readystatechange", () => {
  if (sessionStorage.getItem("came")) return;
  sessionStorage.setItem("came", "once");
  document.documentElement.dataset.made = "older";
}, { once: true })"""


@pytest.mark.parametrize("path", ["/", "/club", "/c/"])
def test_the_real_server_and_a_page_from_before(browser, tmp_path, made_night, capsys, path):  # noqa: F811
    """The first page that this phone gets was made by other files; the next one is the server's own."""
    with running(tmp_path, made_night, lambda person: Sarvam(), times=Times()) as app:
        make_club(["--inviter", "Asha", "--club", "Our street", "--address", app.address, "--db", str(tmp_path / "club.db")], night=made_night)
        address = capsys.readouterr().out.split()[0] if path == "/c/" else app.address + path
        phone = Phone(browser, "en", [])
        phone.context.add_init_script(f"({OLDER})()")
        phone.open(address)
        phone.wait_until(lambda: len(phone.loaded) == 2, why="it has loaded itself")
        phone.page.wait_for_timeout(QUIET)
        made = phone.ask_js("() => document.documentElement.dataset.made")
        assert len(phone.loaded) == 2 and phone.errors == [] and len(made) == 16
        phone.close()


# At a quiet moment


def test_not_while_the_book_sounds_and_then_at_the_next_quiet_moment(her_own):
    server, page = her_own
    tap(page, "go_on")
    page.wait_for_function("book().currentTime > 0 && !book().paused")
    assert told(server, page) == 0
    tap(page, "pause")
    page.wait_for_timeout(QUIET)
    assert len(page.loaded) == 1 and server.you["line"] >= FIRST + 3


def test_not_while_a_question_is_asked_aloud_and_its_microphone_is_open(her_own):
    server, page = her_own
    tap(page, "go_on")
    asks_aloud(page)
    page.wait_for_function("phone.tracks.some((track) => track.readyState === 'live')")
    assert told(server, page) == 0


def test_not_while_a_question_stands_in_the_field(her_own):
    server, page = her_own
    tap(page, "go_on")
    tap(page, "ask")
    tap(page, "type")
    page.fill("textarea", "Who hid it?")
    assert told(server, page) == 0 and page.input_value("textarea") == "Who hid it?"


def test_not_while_she_reads_by_eye_but_when_the_page_is_put_away(her_own):
    server, page = her_own
    tap(page, "read")
    page.wait_for_selector(".page")
    assert told(server, page) == 0
    page.evaluate("Object.defineProperty(document, 'hidden', { configurable: true, get: () => true })")
    page.wait_for_timeout(QUIET)
    assert len(page.loaded) == 1


def test_not_while_the_clubs_call_is_open_and_then_from_its_page(at_its_page):
    server, page = at_its_page
    server.people = [friend(0)]
    tap(page, "come_in")
    page.wait_for_function("window.call?.room")
    assert told(server, page) == 0
    tap(page, "leave")
    page.wait_for_timeout(QUIET)
    assert len(page.loaded) == 1


def test_not_while_a_name_stands_in_the_field_of_a_door_also_when_the_field_is_put_away(opened):
    server, phone = opened(TogetherServer, "/c/k7Qm2x")
    server.door["names"] = [{"id": 5, "name": "Meera", "colour": 1, "taken": False}]
    page = loads(phone())
    tap(page, "somebody_else")
    page.fill("#name", "Anu")
    assert told(server, page) == 0
    tap(page, "to_names")
    page.wait_for_timeout(QUIET)
    assert page.loaded == [], "Back keeps what was typed"
    tap(page, "somebody_else")
    page.fill("#name", "")
    page.wait_for_timeout(QUIET)
    assert len(page.loaded) == 1


def test_not_while_a_letter_is_written(at_its_page):
    """What stands in the field of a letter is held by the page's model, also behind another screen."""
    server, page = at_its_page
    page.evaluate("const field = document.body.appendChild(document.createElement('textarea')); field.value = 'I would have been too shy as well.'")
    assert told(server, page) == 0
    page.evaluate("document.querySelector('body > textarea').value = ' '")
    page.wait_for_timeout(QUIET)
    assert len(page.loaded) == 1


def test_nor_while_one_is_kept_behind_another_screen(at_its_page):
    _, page = at_its_page
    page.evaluate("""() => import("/page/js/made.js").then(({ loadsAnew }) => {
      const line = { greeted: true }, off = { mic: { state: "off" }, call: { wanted: null, inside: null } };
      window.hers = { ...off, book: { playing: false }, waiting: 0, you: {}, cards: { isOpen: false, untold: [] }, letters: { draft: "I would have" } };
      loadsAnew(line, window.hers);
      line.made("new");
    })""")
    page.wait_for_timeout(QUIET)
    assert page.loaded == []
    page.evaluate("void (window.hers.letters.draft = '')")
    page.wait_for_timeout(QUIET)
    assert len(page.loaded) == 1


def test_not_while_a_club_is_being_started_of_which_nothing_is_kept_yet(starting):
    server, page = starting
    tap(page, "start_a_club")
    page.wait_for_selector(".ways")
    assert told(server, page) == 0
    tap(page, "step_back")
    page.wait_for_timeout(QUIET)
    assert len(page.loaded) == 1


def test_not_a_page_that_a_newer_one_has_replaced_for_it_would_take_her_place_back(at_its_page):
    server, page = at_its_page
    server.say({"t": "made", "word": "new"})
    server.say({"t": "replaced"})
    page.wait_for_timeout(QUIET)
    assert page.loaded == []


def test_not_while_there_is_no_line_for_nothing_would_come(at_its_page):
    server, page = at_its_page
    server.say({"t": "made", "word": "new"})
    server.drop(stay_away=True)
    page.wait_for_timeout(QUIET)
    assert page.loaded == []
    server.open = True
    page.wait_for_timeout(5000 + QUIET)  # the longest wait between two tries of a line, and a quiet moment
    assert told(server, page) == 1
