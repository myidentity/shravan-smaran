"""Every screen with which a club is started, sent for and come into, and how a page is brought to it. The tests go through all of them; so do the pictures.

    PICTURES=1 python -m tests.page_starting_screens <folder> [a part of a name, or =name ...]
"""

import sys
import tempfile
from pathlib import Path

from tests.page_browser import settle
from tests.page_hindi import OF_PICTURES
from tests.page_server import LINK, a_night
from tests.page_starting_browser import SHEET, StartingServer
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


# ---- starting a club, on the page of `/club`


def _start(page):
    page.evaluate(SHEET, "none")
    _tap(page, "start_a_club")
    page.wait_for_selector(".ways")


def _to_the_people(page, many=0, her="Asha"):
    _start(page)
    _tap(page, "next")
    if many:
        _tap(page, "add_name")
        for name in FRIENDS[:many]:
            page.fill("#friend-name", name)
            page.keyboard.press("Enter")
        if many < 11:
            _tap(page, "step_back")
    page.fill("#her-name", her)
    page.evaluate("document.activeElement.blur()")


def start_how(club, code):
    return _start


def start_nobody_yet(club, code):
    return lambda page: _to_the_people(page, her="")


def start_one(club, code):
    return lambda page: _to_the_people(page, 1)


def start_three(club, code):
    return lambda page: _to_the_people(page, 3)


def start_four(club, code):
    return lambda page: _to_the_people(page, 4)


def start_seven(club, code):
    return lambda page: _to_the_people(page, 7)


def start_eleven(club, code):
    return lambda page: _to_the_people(page, 11)


def start_apart(club, code):
    return lambda page: (_start(page), _tap(page, "way", "apart"), _tap(page, "next"), page.fill("#her-name", "Asha"), page.evaluate("document.activeElement.blur()"))


def _to_write(page, many):
    _start(page)
    _tap(page, "way", "letters")
    page.evaluate("document.querySelector('[data-press=next]').click()")
    _tap(page, "add_name")
    for name in FRIENDS[:many]:
        page.fill("#friend-name", name)
        page.keyboard.press("Enter")
    _tap(page, "step_back")
    page.fill("#her-name", "Asha")
    page.evaluate("document.activeElement.blur()")


def start_how_and_we_write(club, code):
    return lambda page: (_start(page), _tap(page, "way", "letters"))


def start_to_write_two(club, code):
    return lambda page: _to_write(page, 2)


def start_to_write_seven(club, code):
    return lambda page: _to_write(page, 7)


def start_without_her_name(club, code):
    return lambda page: (_to_the_people(page, 3, her=""), _tap(page, "invite"), page.wait_for_selector(".notice:not(:empty)"))


def start_eleven_and_no_more_today(club, code):
    club.whys["start_club"] = "clubs"
    return lambda page: (_to_the_people(page, 11), _tap(page, "invite"), page.wait_for_selector(".notice:not(:empty)"))


def start_long_names(club, code):
    def go(page):
        _to_the_people(page, 2, her=LONG_NAME)
        _tap(page, "add_name")
        page.fill("#friend-name", LONG_NAME)
        page.keyboard.press("Enter")
        _tap(page, "step_back")
        _our_name(page, LONGEST_CLUB[code])
        _tap(page, "name_done")

    return go


def _our_name(page, name):
    _tap(page, "our_name")
    page.fill("#our-name", name)


def start_a_name_with_the_keyboard(club, code):
    return lambda page: (_to_the_people(page, 2), _tap(page, "add_name"), page.fill("#friend-name", "Nikhil"), _keyboard(page))


def _adding(page, *names, then=""):
    _start(page)
    _tap(page, "next")
    _tap(page, "add_name")
    for name in names:
        page.fill("#friend-name", name)
        page.keyboard.press("Enter")
    page.fill("#friend-name", then)
    _keyboard(page)


def start_one_added_with_the_keyboard(club, code):
    return lambda page: _adding(page, "Meera")


def start_a_fourth_with_the_keyboard(club, code):
    return lambda page: _adding(page, *FRIENDS[:3], then="Anu")


def start_ten_added_with_the_keyboard(club, code):
    return lambda page: _adding(page, *FRIENDS[:10])


def start_long_names_added_with_the_keyboard(club, code):
    return lambda page: _adding(page, LONG_NAME, LONG_NAME, LONG_NAME)


def start_her_name_with_the_keyboard(club, code):
    return lambda page: (_to_the_people(page, 2), page.locator("#her-name").focus(), _keyboard(page))


def start_our_name_with_the_keyboard(club, code):
    return lambda page: (_to_the_people(page), _our_name(page, CLUB[code]), _keyboard(page))


def start_the_hour(club, code):
    return lambda page: (_to_the_people(page), _tap(page, "when"))


def start_the_hour_late_today(club, code):
    club.visit["india"] = {"weekday": 2, "half_hours": 47}
    return lambda page: (_to_the_people(page), _tap(page, "when"))


def _the_letter(page):
    _to_the_people(page, 1)
    _tap(page, "invite")
    page.wait_for_selector(".to-copy")


def start_letter(club, code):
    return _the_letter


def _copies(page, works):
    does = "async () => {}" if works else "async () => { throw new DOMException('no', 'NotAllowedError'); }"
    page.evaluate(f"Object.defineProperty(navigator, 'clipboard', {{ configurable: true, value: {{ writeText: {does} }} }})")
    _tap(page, "copy")
    page.wait_for_selector(".notice:not(:empty)")


def start_letter_copied(club, code):
    return lambda page: (_the_letter(page), _copies(page, True))


def start_letter_not_copied(club, code):
    return lambda page: (_the_letter(page), _copies(page, False))


SCREENS = {
    name: value
    for name, value in list(globals().items())
    if callable(value) and getattr(value, "__module__", None) == __name__ and value.__code__.co_varnames[:2] == ("club", "code") and not name.startswith("_")
}


def server_for(name):
    """Which stand-in it needs."""
    return StartingServer if name.startswith("start_") else TogetherServer


def path_of(name):
    return "/club" if name.startswith("start_") else f"/c/{LINK}"


def bring(name, club, code, phone, **more):
    """The page of a phone that shows this screen. `phone` opens `path_of(name)` of the server `server_for(name)`."""
    club.speaks(code)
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
            for code in OF_PICTURES:
                for look, high in (("light", 844), ("dark", 844), ("light", 664), ("dark", 664)):
                    _picture(browser, folder, name, code, look, high)
        browser.close()


def _picture(browser, folder, name, code, look, high):
    from tests.page_browser import opener

    with tempfile.TemporaryDirectory() as made:
        club, opened = server_for(name)(Path(made)), []
        try:
            page = bring(name, club, code, opener(browser, club, opened, path=path_of(name)), size=(390, high), look=look)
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
