"""A club on its page in Night Two: which night its room says that it is in, for whom it is Night One once more, and that inside Night Two everything is of that night: its lines, its
pictures at their lines, its seconds in each language, its end and its cards. Nobody is told of it, and no page asks for it, before the room is in it."""

import pytest

from tests.made_night import CALLED
from tests.made_pictures import FOLDERS, ROWS
from tests.page_browser import live, press, settle, until, wait_for, words
from tests.page_cards_server import NIGHT, NIGHT_TWO
from tests.page_hindi import LANGUAGES
from tests.page_server import PLAIN, PLAIN_IN_TWO, a_night, the_night_after
from tests.page_together_browser import browser, club, friend, friends, phone  # noqa: F401
from tests.page_together_night_screens import SCREENS as NIGHTS
from tests.page_together_screens import SCREENS, YOU, bring
from tests.test_page_nights_inside import WATCH

pytestmark = pytest.mark.browser
ME, A_LINE = 2, 0.6
ROOM_TWO = {"en": "Milestone Two · The lamp on the hill", "kn": "ಮೈಲಿಗಲ್ಲು 2 · ಗುಡ್ಡದ ದೀಪ", "hi": "पड़ाव दो · पहाड़ी का दीया"}
NOT_YET = {"en": "Not everybody is at Milestone One yet.", "kn": "ಎಲ್ಲರೂ ಇನ್ನೂ ಮೈಲಿಗಲ್ಲು 1 ತಲುಪಿಲ್ಲ.", "hi": "अभी सबका पड़ाव एक पूरा नहीं हुआ।"}
CODES = pytest.mark.parametrize("code", LANGUAGES)


def ends(club):  # noqa: F811
    one, two = club.book.nights
    return one.last, two.first, two.last


def short(club, many=12):  # noqa: F811
    one = a_night(lines=many, seconds_a_line=A_LINE)
    club.read(one, the_night_after(one, lines=many, seconds_a_line=A_LINE))
    return club


def in_the_room(club, *others, code="en"):  # noqa: F811
    """She has finished Night One, and so have these others."""
    club.speaks(code)
    club.be(code, "room", YOU).people = list(others)
    club.has_reached(ends(club)[0], ME, *(one["id"] for one in others))
    return club


def asked_for_two(club):  # noqa: F811
    return [code for number, code in club.nights_asked if number == 2]


def meta(page):
    return page.locator('[data-key="meta"]').inner_text().split("\n")


# ---- the room says which night it is


@CODES
def test_the_room_names_night_two_what_it_is_called_and_its_minutes_before_the_count(club, phone, code):  # noqa: F811
    club.read(a_night(seconds=6 * 60.0), the_night_after(a_night(seconds=6 * 60.0), seconds=10 * 60.0))
    in_the_room(club, *friends(1), code=code)
    page = phone(locale=f"{code}-IN", wait=".gather")
    page.wait_for_selector(f"text={ROOM_TWO[code]}")
    assert meta(page) == [ROOM_TWO[code], {"en": "10 minutes", "kn": "10 ನಿಮಿಷ", "hi": "10 मिनट"}[code]]
    said = words(page)
    assert NOT_YET[code] not in said and {"en": "Nobody had to read", "kn": "ಮೊದಲೇ ಏನೂ", "hi": "पहले से कुछ"}[code] not in said
    assert page.locator('button[data-press="start"]').count() == 1


@CODES
def test_for_somebodys_sake_it_is_night_one_and_that_is_said_without_a_name(club, phone, code):  # noqa: F811
    in_the_room(club, friend(0), code=code).people += [friend(2, name="Nikhil")]
    page = phone(locale=f"{code}-IN", wait=".gather")
    page.wait_for_selector(f"text={NOT_YET[code]}")
    assert page.locator(".for-others").inner_text() == NOT_YET[code]
    assert meta(page)[0] == {"en": "The banyan tree", "kn": "ಆಲದ ಮರ", "hi": "बरगद का पेड़"}[code] and CALLED[code] not in words(page)
    assert asked_for_two(club) == [] and page.locator('button[data-press="start"]').count() == 1


def test_who_has_not_finished_night_one_is_told_nothing_of_it(club, phone):  # noqa: F811
    club.be("en", "room", YOU).people = friends(2)
    club.has_reached(ends(club)[2], 1, 3)
    page = phone(wait=".gather")
    page.wait_for_selector(".meta >> text=The banyan tree")
    said = page.content()
    assert not [one for one in (NOT_YET["en"], "Milestone Two", CALLED["en"], "not_everybody", "for-others") if one in said] and asked_for_two(club) == []


def test_it_follows_whoever_comes_and_goes_before_the_count_and_while_it_runs(club, phone):  # noqa: F811
    both, new = friends(1), friend(2)
    in_the_room(club, *both).count_ms = 60_000
    page = phone(wait=".gather")
    page.wait_for_selector(f"text={ROOM_TWO['en']}")
    club.tell_state(people=[*both, new])
    page.wait_for_selector(f"text={NOT_YET['en']}")
    assert ROOM_TWO["en"] not in words(page) and meta(page)[0] == "The banyan tree"
    club.tell_state(people=both)
    page.wait_for_selector(f"text={ROOM_TWO['en']}")
    press(page, "start")
    page.wait_for_selector(".counting")
    assert page.locator('[data-key="night"]').inner_text() == ROOM_TWO["en"]
    club.tell_state(people=[*both, new])
    page.wait_for_selector(f".counting >> text={NOT_YET['en']}")
    assert page.locator('[data-key="night"]').count() == 1 and ROOM_TWO["en"] not in words(page)
    club.tell_state(people=both)
    page.wait_for_selector(f".counting >> text={ROOM_TWO['en']}")


def test_whoever_stopped_in_the_middle_is_told_no_night_in_a_count_that_may_lead_into_another(club, phone):  # noqa: F811
    """She stands in Night Two; somebody new has pressed "Start the book": it will be Night One."""
    in_the_room(club, friend(0)).people += [friend(2)]
    club.you |= {"line": ends(club)[1] + 3, "in_book": True}
    club.count = {"by": 3, "left_ms": 4000}
    page = phone(wait=".counting")
    assert page.locator('[data-key="night"]').count() == 0 and "Night" not in words(page)


# The markup, but for the address of a made-up picture, and for the order in which an element was given its attributes: that goes by whether it stood there before.
AS_DRAWN = """() => {
  const app = document.getElementById("app").cloneNode(true);
  for (const node of app.querySelectorAll("*")) {
    const given = [...node.attributes].map(({ name, value }) => [name, value]).sort(([a], [b]) => (a < b ? -1 : 1));
    for (const [name] of given) node.removeAttribute(name);
    for (const [name, value] of given) node.setAttribute(name, value);
  }
  return app.innerHTML.replace(/blob:[^"]*/g, "");
}"""
OF_ONE = ("here_two", "here_four", "here_twelve", "here_in_the_middle_of_the_book", "counting_two", "book_four", "stopped_with_friends", "the_end_with_friends")


@pytest.mark.parametrize("name", OF_ONE)
def test_with_one_night_here_every_screen_is_what_it_is_while_nobody_has_finished_it(club, phone, name, tmp_path):  # noqa: F811
    """And while nobody has finished Night One, nothing on a page says that there are two."""
    drawn = []
    for second in (True, None):
        read = club.read
        club.read = lambda night, _=True, second=second, read=read: read(night, second)
        page = bring(name, club, "en", phone, SCREENS)
        club.read = read
        page.wait_for_timeout(200)
        drawn.append(page.evaluate(AS_DRAWN))
    assert drawn[0] == drawn[1]
    assert asked_for_two(club) == [] and not [one for one in ("Milestone Two", CALLED["en"], NOT_YET["en"]) if one in drawn[0]]


def test_her_page_asks_for_night_two_only_when_the_room_is_in_it(club, phone):  # noqa: F811
    """From the club's page into the room, where somebody has not finished Night One and then goes."""
    last, _, _ = ends(club)
    club.be("en", "door", YOU, line=club.book.nights[0].first).people = [friend(0), friend(2)]
    club.has_reached(last, ME, 1)
    club.page = {"people": [], "mine": "finished", "night": 1, "begins": 2}
    page = phone(wait=".our-club")
    live(page)
    assert asked_for_two(club) == []
    press(page, "come_in")
    page.wait_for_selector(f"text={NOT_YET['en']}")
    page.wait_for_timeout(300)
    assert asked_for_two(club) == [] and page.evaluate("new URL(book().src).pathname") == "/sound/en.m4a"
    club.tell_state(people=[friend(0)])
    page.wait_for_selector(f"text={ROOM_TWO['en']}")
    wait_for(page, lambda: asked_for_two(club) == ["en"])
    until(page, "new URL(book().src).pathname === '/sound/2/en.m4a'")


# ---- inside it


@CODES
def test_from_the_count_to_its_end_everything_is_of_night_two(club, phone, code):  # noqa: F811
    """Its lines at their own seconds, each picture from its own line and none of Night One, its end, and its own three cards, though those of Night One wait too."""
    last, first, end = ends(short(club))
    in_the_room(club, friend(0), code=code).count_ms = 200
    club.hold(*NIGHT, due=0, new=code == "en")  # of today and not looked at yet, or of another day and come back
    club.gives_two = list(NIGHT_TWO)
    page = phone(locale=f"{code}-IN", wait=".gather")
    page.wait_for_selector(f"text={ROOM_TWO[code]}")
    page.evaluate(WATCH)
    live(page)
    press(page, "start")
    page.wait_for_selector(".sheet p.now")
    assert page.locator("p.now").inner_text() == PLAIN_IN_TWO[code] and meta(page)[0] == CALLED[code]
    assert page.evaluate("new URL(book().src).pathname") == f"/sound/2/{code}.m4a"
    page.wait_for_selector('[data-key="over"]', timeout=20_000)
    assert page.locator('[data-key="over"]').inner_text() == {"en": "You reached Milestone Two.", "kn": "ಮೈಲಿಗಲ್ಲು 2 ತಲುಪಿದಿರಿ.", "hi": "पड़ाव दो पूरा हुआ।"}[code]
    told = [message["line"] for message in club.said("at")]
    assert set(told) | {first} == set(range(first, end + 1))
    stood, starts = page.evaluate("stood"), club.second[code]["starts"]
    at = {first + after: f"/picture/{FOLDERS[2]}/{name}.webp" for after, name in ROWS}
    own = {address: min(line for line, of in at.items() if of == address) for address in at.values()}
    assert {one["pic"] for one in stood} == set(at.values()), "and none of Milestone One"
    while_read = [one for one in stood if one["line"]]  # after the last line its picture stays
    assert not [one for one in while_read if one["line"] < own[one["pic"]] or one["at"] < starts[str(own[one["pic"]])] - 0.1], "one stood there before its own line, or its own second"
    page.wait_for_selector('button[data-press="cards"]')
    live(page)
    press(page, "cards")
    page.wait_for_selector(".phone:not(.sheet) h1")
    said = words(page)
    assert NIGHT_TWO[0]["question"][code] in said and NIGHT[0]["question"][code] not in said


def test_line_354_never_runs_on_into_355(club, phone):  # noqa: F811
    last, first, _ = ends(short(club, 8))
    club.be("en", "paused", YOU, line=last - 1).people = [friend(0, "reading", first + 3)]
    club.has_reached(last, 1)
    page = phone(wait=".sheet")
    live(page)
    press(page, "go_on")
    page.wait_for_selector("text=You reached Milestone One.")
    page.wait_for_timeout(1500)
    said = words(page)
    assert PLAIN_IN_TWO["en"] not in said and CALLED["en"] not in said and "Milestone Two" not in said
    assert max(message["line"] for message in club.said("at")) == last and asked_for_two(club) == [] and club.you["line"] == last


def test_stopping_asking_and_going_on_stay_at_her_line_of_night_two(club, phone):  # noqa: F811
    _, first, _ = ends(club)
    club.be("en", "paused", YOU, line=first + 4).people = []
    page = phone(wait=".sheet")
    live(page)
    press(page, "go_on")
    until(page, "!book().paused && book().currentTime > 0")
    assert page.evaluate("new URL(book().src).pathname") == "/sound/2/en.m4a" and page.evaluate("book().currentTime") >= 4
    live(page)
    press(page, "ask")
    wait_for(page, lambda: club.said("ask"))
    assert first + 4 <= club.said("ask")[0]["line"] <= first + 6
    live(page)
    press(page, "back")
    page.wait_for_selector("text=Your place is kept.")
    assert page.locator("p.now").inner_text() == PLAIN_IN_TWO["en"] and meta(page)[0] == CALLED["en"]


def test_after_a_lost_line_the_server_is_told_the_line_of_night_two_again(club, phone):  # noqa: F811
    _, first, _ = ends(club)
    club.be("en", "paused", YOU, line=first + 2)
    page = phone(wait=".sheet")
    live(page)
    press(page, "go_on")
    until(page, "!book().paused && book().currentTime > 0")
    club.drop()
    wait_for(page, lambda: len(club.said("hello")) == 2)
    heard = len(club.said("at"))
    wait_for(page, lambda: len(club.said("at")) > heard)
    assert min(message["line"] for message in club.said("at")) >= first + 2 and club.you["line"] >= first + 2


def test_while_its_lines_are_late_nothing_of_night_one_is_heard_and_the_screen_says_so(club, phone):  # noqa: F811
    in_the_room(club, friend(0), friend(2)).count_ms = 200
    club.reached.pop(3)  # somebody new: the page has Night One, and its sound
    page = phone(wait=".gather")
    page.wait_for_selector(f"text={NOT_YET['en']}")
    held = []
    page.route("**/night/2/en.json", lambda route: held.append(route))
    club.tell_state(people=[friend(0)])
    page.wait_for_selector("text=Milestone Two")
    live(page)
    press(page, "start")
    page.wait_for_selector(".sheet .seeking")
    assert "The banyan tree" not in words(page) and PLAIN["en"] not in words(page)
    assert page.evaluate("book().paused || new URL(book().src).pathname !== '/sound/en.m4a'") and page.locator(".voice-of").count() == 0
    for route in held:
        route.continue_()
    page.wait_for_selector(f"p.now >> text={PLAIN_IN_TWO['en']}")
    until(page, "new URL(book().src).pathname === '/sound/2/en.m4a' && !book().paused")


# ---- the others beside her


def places(page):
    return page.locator('.progress[role="img"]').get_attribute("aria-label")


def test_where_the_others_are_is_said_of_her_night(club, phone):  # noqa: F811
    page = bring("book_in_two", club, "en", phone, NIGHTS)
    assert places(page) == "How far everybody is: Rajesh, a little ahead; Nikhil, finished; Meera, a little behind"
    last, first, _ = ends(club)
    club.tell_state(people=[friend(0, "ended", last), friend(2, "reading", first + 9)])
    page.wait_for_selector('[aria-label="How far everybody is: Rajesh, a little behind; Nikhil, a little ahead"]')


def test_to_who_reads_night_one_those_in_night_two_have_finished(club, phone):  # noqa: F811
    page = bring("book_in_one_beside_two", club, "en", phone, NIGHTS)
    assert places(page) == "How far everybody is: Rajesh, finished; Nikhil, finished"
    said = page.content()
    assert not [one for one in ("Milestone Two", CALLED["en"], PLAIN_IN_TWO["en"]) if one in said] and asked_for_two(club) == []
    settle(page)
