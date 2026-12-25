"""Her line to the server dies without a word while she sits in the room, and he starts the story."""

import pytest

from tests.walk import in_the_room
from tests.walk import browser, walk  # noqa: F401
from tests.wire import wire_to

pytestmark = pytest.mark.browser


def test_she_is_taken_along_although_her_line_died_before_he_started(walk):  # noqa: F811
    with wire_to(walk.app.port) as wire:
        walk.link = walk.link.replace(f":{walk.app.port}/", f":{wire.port}/")
        raj, guest = in_the_room(walk)
        raj.wait_until(lambda: guest.state()["people"], why="each sees the other")
        guest.wait_until(lambda: guest.ask_js("() => window.madeCall.rooms.size") == 1, why="in the call")
        wire.cut()  # neither the server nor the call can tell her: only the silence does
        raj.tap("start_story")
        raj.wait_until(lambda: raj.place() == "reading", why="his story starts")
        assert guest.place() == "room", "her page knows nothing of it"
        guest.wait_until(lambda: guest.place() == "reading" and (guest.book() or {}).get("playing"), 40, "her story has started too")
