"""The one question before somebody leaves a club, and the door of a friend with its later words, and how a page is brought to each. The tests go through all of them; so do the pictures.

    PICTURES=1 python -m tests.page_leaving_screens <folder> [a part of a name, or =name ...]
"""

import sys
from pathlib import Path

from aiohttp import web

from tests.page_club_screens import FOUR, HOUR, stands
from tests.page_starting_screens import _names, _tap
from tests.page_together_browser import TogetherServer
from tests.page_together_screens import LONG_NAME, LONGEST_CLUB, _dark, pictures

# "Leave this club" on the club's page; where that press is not placed yet, one that does the same
PRESS_LEAVE = """() => {
  let button = document.querySelector('#app button[data-press="leave_club"]');
  if (!button) {
    button = document.createElement("button");
    button.dataset.press = "leave_club";
    document.getElementById("app").append(button);
  }
  button.click();
}"""


class LeavingServer(TogetherServer):
    """A club that can be left, and her own book after it."""

    def _more_addresses(self, app):
        app.router.add_get("/", self._page_for_one)

    async def _page_for_one(self, _):
        return web.Response(text="<!doctype html><title>her own book</title>", content_type="text/html")

    async def _take(self, message):
        """The answer, then `left`, and no `state` between: she is not told that nobody knows her."""
        if message["t"] != "leave_club" or "leave_club" in self.refused:
            return await super()._take(message)
        self.heard.append(message)
        self.you = None
        await self._send({"t": "ok", "n": message["n"]})
        await self._send({"t": "left"})


def asks(page):
    """The question stands there, by the press on the club's page."""
    page.wait_for_timeout(850)
    page.evaluate(PRESS_LEAVE)
    page.wait_for_selector("main.leaving")


def leave(club, code):
    stands(club, code, hour=HOUR, kind="apart")
    return asks


def leave_long_names(club, code):
    stands(club, code, kind="apart", started=True)
    club.name = LONGEST_CLUB[code]
    return asks


def leave_did_not_work(club, code):
    stands(club, code, kind="letters", hour=None)
    club.refused.add("leave_club")
    return lambda page: (asks(page), _tap(page, "leave_sure"), page.wait_for_selector(".notice:not(:empty)"))


def leave_no_connection(club, code):
    stands(club, code, FOUR)
    return lambda page: (asks(page), _dark(club, page))


def door_of_a_club_that_writes(club, code):
    _names(club, taken=(1,))
    club.kind, club.hour = "letters", None
    return lambda page: _tap(page, "i_am", 5)


def door_with_an_hour(club, code):
    _names(club, taken=(1,))
    club.kind = "apart"
    return lambda page: _tap(page, "i_am", 5)


def door_with_an_hour_and_long_names(club, code):
    door_with_an_hour(club, code)
    club.inviter["name"], club.name = LONG_NAME, LONGEST_CLUB[code]


SCREENS = {
    name: value
    for name, value in list(globals().items())
    if callable(value) and getattr(value, "__module__", None) == __name__ and getattr(value, "__code__", None) and value.__code__.co_varnames[:2] == ("club", "code")
}


if __name__ == "__main__":
    pictures(Path(sys.argv[1]), sys.argv[2:], SCREENS)
