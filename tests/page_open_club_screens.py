"""Every screen of a club that anybody may find, of its starter's and at its door, and of taking somebody out of a club, and how a page is brought to each. The tests go through all of them; so do the
pictures.

    PICTURES=1 python -m tests.page_open_club_screens <folder> [a part of a name, or =name ...]
"""

import sys
import tempfile
from pathlib import Path

from tests.page_club_screens import HOUR, NOW, TWELVE, of_the_club
from tests.page_hindi import OF_PICTURES
from tests.page_open_club_server import ABOUT, OpenClubServer
from tests.page_browser import settle
from tests.page_server import LINK, a_night
from tests.page_starting_browser import StartingServer
from tests.page_starting_screens import _keyboard, _our_name, _tap, _to_the_people
from tests.page_together_screens import CLUB, LONG_NAME, LONGEST_CLUB, YOU, _dark

OURS = {"en": ("Slow readers", "No hurry. A few lines to each other when a milestone is reached."), "kn": ("ಕನ್ನಡ ಓದುಗರು", "ಕನ್ನಡದಲ್ಲಿ ಓದುತ್ತೇವೆ, ಕನ್ನಡದಲ್ಲೇ ಬರೆಯುತ್ತೇವೆ.")}
LONGEST_ABOUT = {"en": "For who reads on the way home, tired, and wants to talk about it on the weekend.", "kn": "ಮನೆಗೆ ಹೋಗುವ ದಾರಿಯಲ್ಲಿ ಓದುವವರಿಗೆ, ಆಮೇಲೆ ವಾರದ ಕೊನೆಗೆ ಅದರ ಬಗ್ಗೆ ಮಾತಾಡಲು ಬನ್ನಿ."}
MEERA = 3  # `of_the_club(2)`


# ---- starting one, on "Who comes along?"


def _people(page, many=0, way="letters", on=True, about=""):
    _to_the_people(page, many)
    if way != "together":
        _tap(page, "step_back")
        _tap(page, "way", way)
        page.evaluate("document.querySelector('[data-press=next]').click()")
    if on:
        _tap(page, "anybody_finds")
        page.fill("#what-for", about)
        page.evaluate("document.activeElement.blur()")


def start_the_choice_off(club, code):
    return lambda page: _people(page, 2, on=False)


def start_the_choice_on(club, code):
    return lambda page: _people(page, 2)


def start_the_choice_on_and_they_meet(club, code):
    return lambda page: _people(page, way="together", about=ABOUT[code])


def start_the_longest(club, code):
    return lambda page: (_people(page, way="apart", about=LONGEST_ABOUT[code]), page.fill("#her-name", LONG_NAME), _our_name(page, LONGEST_CLUB[code]), _tap(page, "name_done"))


def _said(why, which=None):
    def screen(club, code):
        club.whys["start_club"] = why
        if which:
            club.which["start_club"] = which
        return lambda page: (_people(page, about=LONGEST_ABOUT[code]), _tap(page, "start_the_club"), page.wait_for_selector(".notice:not(:empty)"))

    return screen


def start_the_sentence_cannot_stand(club, code):
    return _said("words", "about")(club, code)


def start_the_name_cannot_stand(club, code):
    return _said("words", "name")(club, code)


def start_they_meet_and_it_cannot_stand(club, code):
    _said("words", "about")(club, code)
    return lambda page: (_people(page, way="together", about=LONGEST_ABOUT[code]), _tap(page, "start_the_club"), page.wait_for_selector(".notice:not(:empty)"))


def start_nobody_answered(club, code):
    return _said("wait")(club, code)


def start_all_for_today(club, code):
    return _said("day")(club, code)


def start_did_not_work(club, code):
    club.refused.add("start_club")
    return lambda page: (_people(page, about=ABOUT[code]), _tap(page, "start_the_club"), page.wait_for_selector(".notice:not(:empty)"))


def start_what_for_with_the_keyboard(club, code):
    return lambda page: (_people(page, about=LONGEST_ABOUT[code]), page.locator("#what-for").focus(), _keyboard(page))


# ---- its page, for who started it


def page_of_who_write(club, code):
    club.on_its_page(code)
    club.has(2, "x", code)
    club.has(3, "x", code)


def page_of_who_meet(club, code):
    club.on_its_page(code, kind="together", hour=HOUR)


def page_while_they_meet(club, code):
    club.on_its_page(code, "shut", kind="together", hour=NOW)


def page_of_who_talk(club, code):
    club.on_its_page(code, "off", kind="apart", hour=HOUR)


def page_with_the_longest_name(club, code):
    club.on_its_page(code)
    club.name = LONGEST_CLUB[code]
    club.has(2, "x", code)


def page_with_the_longest_name_and_no_day(club, code):
    club.on_its_page(code, kind="together")
    club.name = LONGEST_CLUB[code]


def page_of_twelve(club, code):
    club.on_its_page(code, kind="together", hour=HOUR, people=TWELVE)


def page_alone_in_it(club, code):
    club.on_its_page(code)
    club.page = {**club.page, "people": [], "mine": "not_begun"}


def page_of_ours(club, code):
    club.on_its_page(code, "ours", started=False)
    club.name, club.about = OURS[code]


def page_of_ours_alone_in_it(club, code):
    """Whoever comes first into one of the app's own finds nobody there."""
    page_of_ours(club, code)
    club.page = {**club.page, "people": [], "mine": "not_begun"}


def page_of_ours_alone_and_written(club, code):
    page_of_ours_alone_in_it(club, code)
    club.page["mine"] = "finished"
    club.has(0, "x", code, you=True)


def _behind_its_name(door):
    def screen(club, code):
        club.on_its_page(code, door)
        return lambda page: (_tap(page, "its_door"), page.wait_for_selector(".who-finds"))

    return screen


def who_finds_it_on_the_shelf(club, code):
    return _behind_its_name("open")(club, code)


def who_finds_it_off_the_shelf(club, code):
    return _behind_its_name("off")(club, code)


def who_finds_it_nobody_new(club, code):
    return _behind_its_name("shut")(club, code)


def who_finds_it_with_the_longest_name(club, code):
    go = _behind_its_name("off")(club, code)
    club.name = LONGEST_CLUB[code]
    return go


def who_finds_it_no_connection(club, code):
    go = _behind_its_name("open")(club, code)
    return lambda page: (go(page), _dark(club, page))


# ---- somebody of it


def _somebody(club, code, *presses, door="open", name="Meera"):
    club.on_its_page(code, door, kind="together", people=[of_the_club(0), of_the_club(2, name=name), of_the_club(3)])
    return lambda page: [(_tap(page, press, MEERA if press != "answer" else None), page.wait_for_timeout(60)) for press in presses]


def somebody_of_it(club, code):
    return _somebody(club, code, "who")


def somebody_by_invitation(club, code):
    return _somebody(club, code, "who", door="invited")


def somebody_by_invitation_with_a_long_name(club, code):
    return _somebody(club, code, "who", door="invited", name=LONG_NAME)


def somebody_without_a_name(club, code):
    return _somebody(club, code, "who", name="")


def take_out(club, code):
    return _somebody(club, code, "who", "take_out")


def take_out_by_invitation(club, code):
    return _somebody(club, code, "who", "take_out", door="invited")


def take_out_by_invitation_with_a_long_name(club, code):
    return _somebody(club, code, "who", "take_out", door="invited", name=LONG_NAME)


def take_out_did_not_work(club, code):
    club.refused.add("take_out")
    return _somebody(club, code, "who", "take_out", "take_out_sure")


def nobody_new(club, code):
    return _somebody(club, code, "who", "take_out", "take_out_sure")


def nobody_new_with_a_long_name(club, code):
    return _somebody(club, code, "who", "take_out", "take_out_sure", name=LONG_NAME)


# ---- its door


def door_of_ours(club, code):
    club.at_its_door("ours", name=OURS[code][0], about=OURS[code][1])


def door_of_who_meet(club, code):
    club.at_its_door(name=CLUB[code], kind="together")
    club.hour = HOUR


def door_with_the_longest(club, code):
    club.at_its_door(name=LONGEST_CLUB[code], about=LONGEST_ABOUT[code], kind="apart")
    club.hour = HOUR


def door_with_a_name(club, code):
    club.at_its_door(name=CLUB[code], about=ABOUT[code])
    return lambda page: page.fill("#name", YOU)


def door_with_the_keyboard(club, code):
    club.at_its_door(name=CLUB[code])
    return lambda page: (page.locator("#name").focus(), _keyboard(page), page.fill("#name", YOU))


def door_is_shut(club, code):
    club.at_its_door("shut", name=CLUB[code])


# ---- a letter that cannot stand there


def _letter(why):
    def screen(club, code):
        club.on_its_page(code, started=False, mine="finished")
        club.whys["send_letter"] = why
        return lambda page: (_tap(page, "write", 1), page.fill("#letter", LONGEST_ABOUT[code]), _tap(page, "letter_send"), page.wait_for_selector(".notice:not(:empty)"))

    return screen


def letter_cannot_stand(club, code):
    return _letter("words")(club, code)


def letter_nobody_answered(club, code):
    return _letter("wait")(club, code)


SCREENS = {
    name: value
    for name, value in list(globals().items())
    if callable(value) and getattr(value, "__module__", None) == __name__ and value.__code__.co_varnames[:2] == ("club", "code") and not name.startswith("_") and name != "screen"
}


def server_for(name):
    return StartingServer if name.startswith("start_") else OpenClubServer


def path_of(name):
    return "/club" if name.startswith("start_") else f"/c/{LINK}"


def bring(name, club, code, phone, **more):
    """The page of a phone that shows this screen. `phone` opens `path_of(name)` of the server `server_for(name)`."""
    club.speaks(code)
    club.read(a_night(seconds=350))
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
