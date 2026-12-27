"""The rights before the file, the file before the price, and nothing sent before the press: what the server takes and what it refuses, asked without a page."""

import asyncio
import json

import pytest

from tests.keeper_server import a_keeper, let_in
from tests.made_scan import RIGHTS, a_locked_pdf, a_pdf, name_of
from tests.server_web import running

MOST = 104_857_600  # bytes: 100 MiB
TWENTY = a_pdf(20)


class Desk:
    """The keeper with the cookie, who asks for one thing after the other."""

    def __init__(self, server, keeper, headers):
        self.server, self.keeper, self.headers = server, keeper, headers

    async def ask(self, method, address, **more):
        async with self.server.http.request(method, f"{self.server.address}/keeper/{address}", headers=self.headers, **more) as answer:
            told = await answer.read()
            return answer.status, json.loads(told) if answer.content_type == "application/json" else told

    async def rights(self, **other):
        return await self.ask("POST", "rights", json=RIGHTS | other)

    async def brings(self, content, row=None):
        row = row or (await self.rights())[1]["row"]
        return await self.ask("POST", f"file?row={row}", data=content)

    def lies_there(self):
        folder = self.keeper.scans.folder
        return sorted(str(one.relative_to(folder)) for one in folder.rglob("*") if one.is_file()) if folder.exists() else []


@pytest.fixture
async def desk(tmp_path, made_night):
    keeper = a_keeper(tmp_path, made_night)
    async with running(tmp_path, made_night, keeper=keeper) as server:
        yield Desk(server, keeper, await let_in(server))
        assert keeper.sarvam.sent == [], "nobody pressed the price in any of these"


# The rights


async def test_with_its_rights_a_book_may_come(desk):
    status, told = await desk.rights()
    assert status == 200 and len(told["row"]) > 16


@pytest.mark.parametrize(("other", "said"), [
    ({"died": "1966"}, "1965 or earlier"), ({"died": ""}, "1965 or earlier"), ({"died": "about 1900"}, "1965 or earlier"), ({"died": "೧೯೩೭"}, "1965 or earlier"),
    ({"died_at": ""}, "why it is free"), ({"died_at": "somewhere"}, "why it is free"), ({"lies_at": ""}, "source"), ({"lies_at": "http://archive.org/x"}, "source"),
    ({"rights": ""}, "host"), ({"rights": "  "}, "host"), ({"rights_at": ""}, "host"),
    ({"name": " "}, "called"), ({"writer": ""}, "wrote it"), ({"language": "ml"}, "eight languages"), ({"language": ""}, "eight languages"),
])  # fmt: skip
async def test_a_row_that_lacks_something_is_refused_and_no_file_is_taken(desk, other, said):
    status, told = await desk.rights(**other)
    assert status == 409 and said in told["says"] and "row" not in told and told["says"].count(".") == 1
    for row in ("", "none", "None"):
        status, told = await desk.ask("POST", f"file?row={row}", data=a_pdf(2))
        assert status == 409 and "No file was taken" in told["says"]
    assert desk.lies_there() == []


async def test_a_writer_who_died_in_1965_and_a_book_that_is_ancient_pass(desk):
    for died in ("1965", "ancient", " Ancient "):
        assert (await desk.rights(died=died))[0] == 200, died


async def test_what_is_no_form_is_refused_plainly(desk):
    for body in (b"", b"[]", b"{", b"\xff"):
        assert (await desk.ask("POST", "rights", data=body))[0] == 409


# The file


async def test_a_file_lies_under_the_name_of_its_bytes_with_what_was_said_of_it(desk):
    status, told = await desk.brings(TWENTY)
    name = name_of(TWENTY)
    assert (status, told) == (200, {"scan": name})
    assert desk.lies_there() == [f"{name}/row.json", f"{name}/scan.pdf"]
    assert (desk.keeper.scans.folder / name / "scan.pdf").read_bytes() == TWENTY
    about = desk.keeper.scans.about(name)
    assert (about["pages"], about["bytes"], about["row"]["died"], about["row"]["free"]["says"]) == (20, len(TWENTY), 1937, "Its writer died in 1937.")
    status, told = await desk.ask("GET", f"scan/{name}")
    assert (told["pages"], told["rupees"], told["reading"], told["job"], told["after"], told["book"]) == (20, 10.0, None, None, 0, None)


@pytest.mark.parametrize(("content", "said"), [(a_pdf(21), "21 pages, and 20 are the most"), (b"no pdf", "no PDF"), (b"", "no PDF"), (a_locked_pdf(), "locked")])
async def test_what_cannot_be_read_is_said_and_deleted_and_another_file_may_come(desk, content, said):
    row = (await desk.rights())[1]["row"]
    status, told = await desk.brings(content, row)
    assert status == 409 and said in told["says"] and desk.lies_there() == []
    assert (await desk.brings(a_pdf(2), row))[0] == 200


@pytest.fixture
def as_long_as(tmp_path):
    """A PDF of one page and of so many bytes: what stands between its two ends is nothing."""

    def written(size):
        pdf = a_pdf(1)
        end = pdf[pdf.rindex(b"startxref") :]
        with (tmp_path / "long").open("wb") as file:
            file.write(pdf)
            file.seek(size - len(end))
            file.write(end)
        return (tmp_path / "long").open("rb")

    return written


async def test_a_file_of_a_hundred_mib_comes_in_whole(desk, as_long_as):
    status, told = await desk.brings(as_long_as(MOST))
    assert status == 200 and desk.keeper.scans.about(told["scan"])["bytes"] == MOST


@pytest.mark.parametrize("says_how_long", [True, False])
async def test_of_one_byte_more_nothing_is_kept(desk, as_long_as, says_how_long):
    file = as_long_as(MOST + 1)

    async def in_pieces():
        while piece := file.read(2**20):
            yield piece

    try:
        status, told = await desk.brings(file if says_how_long else in_pieces())
        assert status == 409 and "larger than 100 MiB" in told["says"]
    except ConnectionError:
        pass  # the server had answered and hung up while the rest was still coming
    assert desk.lies_there() == []


async def test_a_browser_that_goes_away_in_the_middle_leaves_nothing(desk):
    row = (await desk.rights())[1]["row"]

    async def breaks_off():
        yield TWENTY[:1000]
        await asyncio.sleep(0.05)
        assert len(desk.lies_there()) == 1
        raise RuntimeError("gone")

    with pytest.raises(Exception):  # noqa: B017
        await desk.brings(breaks_off(), row)
    await asyncio.sleep(0.1)
    assert desk.lies_there() == []


async def test_what_a_killed_server_had_half_received_is_deleted_at_the_next_start(tmp_path, made_night):
    keeper = a_keeper(tmp_path, made_night)
    keeper.scans.folder.mkdir()
    (keeper.scans.folder / "coming-0123").write_bytes(b"half")
    async with running(tmp_path, made_night, keeper=keeper):
        assert list(keeper.scans.folder.iterdir()) == []


async def test_a_page_is_drawn_once_and_only_one_that_is_there(desk):
    name = (await desk.brings(a_pdf(3)))[1]["scan"]
    status, picture = await desk.ask("GET", f"scan/{name}/page/3.webp")
    assert status == 200 and picture[:4] == b"RIFF" and picture[8:12] == b"WEBP"
    made = (desk.keeper.scans.folder / name / "pages" / "003.webp").stat().st_mtime_ns
    assert (await desk.ask("GET", f"scan/{name}/page/3.webp"))[1] == picture
    assert (desk.keeper.scans.folder / name / "pages" / "003.webp").stat().st_mtime_ns == made
    for number in (0, 4, 99):
        assert (await desk.ask("GET", f"scan/{name}/page/{number}.webp"))[0] == 404
