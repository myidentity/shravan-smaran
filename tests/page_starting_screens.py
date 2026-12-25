"""Every screen with which a club is started, sent for and come into, and how a page is brought to it. The tests go through all of them; so do the pictures.

    PICTURES=1 python -m tests.page_starting_screens <folder> [a part of a name, or =name ...]
"""

import sys
import tempfile
from pathlib import Path

from tests.page_browser import settle
from tests.page_server import a_night
from tests.page_together_browser import TogetherServer
from tests.page_together_screens import CLUB, LONG_NAME, LONGEST_CLUB, YOU

FRIENDS = ["Meera", "Rajesh", "Nikhil", "Anu", "Appa", "Divya", "Kiran", "Savitri", "Farhan", "Lakshmi", "Prakash"]
SUNDAY = {"meeting": False, "days": 2, "weekday": 6, "of_day": 20, "minute": 0, "left_ms": 169_200_000}
OTHER = "another-club"


def _tap(page, name, value=None):
    more = "" if value is None else f'[data-value="{value}"]'
    button = page.locator(f'button[data-press="{name}"]{more}').first
    button.wait_for()
    page.wait_for_timeout(850)
    button.click()


def _keyboard(page):
    """The phone's keyboard is open."""
    page.evaluate(
        "() => { const high = innerHeight - (innerHeight > 740 ? 300 : 270);"
        " Object.defineProperty(visualViewport, 'height', { get: () => high }); visualViewport.dispatchEvent(new Event('resize')); }"
    )


# Each takes the club and the language, says how things stand, and gives back what is left to do on the page.

# ---- the door of a friend


def _names(club, many=3, taken=()):
    club.inviter, club.hour = {"id": 1, "name": "Asha", "colour": 0}, SUNDAY
    names = [{"id": k + 5, "name": name, "colour": k + 1, "taken": k in taken} for k, name in enumerate(FRIENDS[:many])]
    club.door = {"names": names, "free": list(range(many + 1, 12)), "full": many == 11}


def _holds(**places):
    """What this phone keeps already, by the place of it; it is known from the page's first moment on."""

    def go(page):
        page.evaluate("(kept) => Object.entries(kept).forEach(([place, held]) => localStorage.setItem(`club:${place}`, JSON.stringify(held)))", places)
        page.reload()
        page.wait_for_selector("main:not(.awaited)")
        settle(page)

    return go


def door_who_are_you(club, code):
    _names(club)
    return lambda page: _tap(page, "i_am", 5)


def door_one_is_in(club, code):
    _names(club, taken=(1,))
    return lambda page: _tap(page, "i_am", 7)


def door_one_name(club, code):
    _names(club, 1)


def door_seven_names(club, code):
    _names(club, 7, taken=(2,))


def door_eight_names(club, code):
    _names(club, 8)


def door_eleven_names(club, code):
    _names(club, 11, taken=(1, 4))
    return lambda page: _tap(page, "i_am", 5)


def door_a_name_was_taken(club, code):
    _names(club)

    def go(page):
        _tap(page, "i_am", 5)
        _names(club, taken=(0,))
        club.tell_state()
        page.wait_for_selector(".notice:not(:empty)")

    return go


def door_long_names(club, code):
    _names(club)
    club.inviter["name"], club.name = LONG_NAME, LONGEST_CLUB[code]
    club.door["names"][0]["name"] = LONG_NAME


def door_somebody_else(club, code):
    _names(club)
    return lambda page: (_tap(page, "somebody_else"), page.fill("#name", YOU))


def door_somebody_else_with_the_keyboard(club, code):
    then = door_somebody_else(club, code)
    return lambda page: (then(page), _keyboard(page))


def door_without_names(club, code):
    _names(club, 0)


def door_without_names_with_the_keyboard(club, code):
    _names(club, 0)
    return lambda page: (page.locator("#name").focus(), _keyboard(page), page.fill("#name", YOU))


def door_here_before(club, code):
    _names(club)
    return _holds(**{"/": {"secret": "hers"}})


def door_in_another_club(club, code):
    _names(club)
    return _holds(**{OTHER: {"secret": "hers", "name": CLUB[code], "colour": 1}})


def door_in_a_club_from_before(club, code):
    _names(club)
    return _holds(**{OTHER: {"secret": "hers"}})


def door_in_a_club_with_a_long_name(club, code):
    _names(club)
    return _holds(**{OTHER: {"secret": "hers", "name": LONGEST_CLUB[code]}})


SCREENS = {
    name: value
    for name, value in list(globals().items())
    if callable(value) and getattr(value, "__module__", None) == __name__ and value.__code__.co_varnames[:2] == ("club", "code") and not name.startswith("_")
}


def bring(name, club, code, phone, **more):
    """The page of a phone that shows this screen."""
    club.read(a_night(seconds=350))
    club.name = CLUB[code]
    then = SCREENS[name](club, code)
    page = phone(locale=f"{code}-IN", wait="main", **more)
    page.wait_for_selector("main:not(.awaited)")
    settle(page)
    if then:
        then(page)
    page.wait_for_timeout(150)
    return page


def pictures(folder, wanted):
    from playwright.sync_api import sync_playwright

    folder.mkdir(parents=True, exist_ok=True)
    with sync_playwright() as play:
        browser = play.chromium.launch(args=["--use-fake-ui-for-media-stream", "--use-fake-device-for-media-stream"])
        for name in [name for name in SCREENS if not wanted or any(part == f"={name}" or part in name for part in wanted)]:
            for code in ("en", "kn"):
                for look, high in (("light", 844), ("dark", 844), ("light", 664), ("dark", 664)):
                    _picture(browser, folder, name, code, look, high)
        browser.close()


def _picture(browser, folder, name, code, look, high):
    from tests.page_browser import opener

    with tempfile.TemporaryDirectory() as made:
        club, opened = TogetherServer(Path(made)), []
        try:
            page = bring(name, club, code, opener(browser, club, opened), size=(390, high), look=look)
            page.screenshot(path=folder / f"{name}--{code}--{look}--{high}.png")
            print(name, code, look, high, *page.problems)
        except Exception as problem:
            print("FAILED", name, code, look, high, str(problem)[:300])
        finally:
            for context in opened:
                context.close()
            club.stop()


if __name__ == "__main__":
    pictures(Path(sys.argv[1]), sys.argv[2:])
