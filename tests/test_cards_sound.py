"""The address of one side of a night's card: the same file for everybody, and only of a card that is given."""

import pytest

from yarl import URL

from tests.server_web import running

THERE = "/card-sound/en/1/front.m4a"


async def ask(server, path, **headers):
    async with server.http.get(URL(server.address + path, encoded=True), headers=headers) as answer:
        await answer.read()
        return answer


async def test_a_side_that_was_made_is_given_in_byte_ranges_and_as_an_iphone_wants_it(tmp_path, made_night):
    async with running(tmp_path, made_night) as server:
        whole = await ask(server, THERE)
        part = await ask(server, THERE, Range="bytes=0-1")
        assert (whole.status, whole.headers["Content-Type"], part.status) == (200, "audio/mp4", 206)
        assert part.headers["Content-Range"].startswith("bytes 0-1/")


@pytest.mark.parametrize(
    "address",
    ["/card-sound/en/1/back.m4a", "/card-sound/kn/1/front.m4a", "/card-sound/en/2/front.m4a", "/card-sound/xx/1/front.m4a",
     "/card-sound/en/-1/front.m4a", "/card-sound/en/%2e%2e/front.m4a", "/card-sound/en/1/side.m4a", "/card-sound/en/99999999999999999999/front.m4a"],
)  # fmt: skip
async def test_anything_else_is_not_there(tmp_path, made_night, address):
    async with running(tmp_path, made_night) as server:
        assert (await ask(server, address)).status == 404
