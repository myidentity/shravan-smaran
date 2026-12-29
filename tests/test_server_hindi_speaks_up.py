"""What a page is told of whether Svaram puts somebody right by itself, for a reader of Hindi in whose language it waits until it is asked: in a club that meets, and at the open evening."""

import pytest

from tests.made_hindi import opened, with_hindi
from tests.made_night import night_in
from tests.server_visitor import Visitor, running

pytestmark = pytest.mark.asyncio
ON = {"languages": "en,kn,hi", "languages_of_talks": "en,kn,hi", "languages_of_evenings": "en,kn,hi"}


@pytest.fixture
def night(tmp_path):
    book = night_in(tmp_path / "book")
    return opened(book, with_hindi(tmp_path, book))


@pytest.mark.parametrize(("waits_in", "english", "hindi"), [("hi", True, False), ("", True, True)])
async def test_no_more_is_promised_to_a_reader_of_hindi_than_svaram_does_in_a_club_and_at_the_open_evening(tmp_path, night, waits_in, english, hindi):
    async with running(tmp_path, night, **ON, only_when_asked_in=waits_in) as server:
        asha, ravi = await server.guest(name="Asha"), await server.guest(name="Ravi", language="hi")
        assert (asha.state["speaks_up"], ravi.state["speaks_up"]) == (english, hindi) and ravi.state["you"]["language"] == "hi"
        server.pages += 1
        visit = await Visitor(await server.http.ws_connect(f"{server.address}/ws"), None, f"page-{server.pages}").join("hi")
        assert visit.state["you"]["language"] == "hi" and visit.state["speaks_up"] is hindi
