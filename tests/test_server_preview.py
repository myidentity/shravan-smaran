"""What a messenger shows for an address of this app: the same few lines for each page, one picture, and nothing that tells whose club it is."""

import re
import struct

import pytest
from aiohttp.test_utils import TestClient, TestServer

from server.app import PAGE, create_app
from server.preview import lines_of
from server.store import Store
from server.ways import STARTED_ON_THE_PAGE, in_the_store
from tests.made_written import MadeWritten
from tests.server_web import StandInCalls

HOST = "entry.example.org"
SAYS = "A book that reads to you, shows you each moment, and answers when you are lost."
LINES = re.compile(r'<meta (?:name|property)="(?:description|og:|twitter:)[^>]*>')
HEAVIEST = 300_000  # bytes: some messengers show no larger one


async def pages(tmp_path, night, *addresses, host=HOST, **how):
    """What the real pages say, from a server with a club of each of the three ways."""
    path = tmp_path / "club.db"
    store = Store(path)
    links = [store.make_club("Asha", f"Friends of {kind}", None, night.first, 0.0)[0] for kind in STARTED_ON_THE_PAGE]
    with store.change():
        for link, way in zip(links, STARTED_ON_THE_PAGE, strict=True):
            store.db.execute("UPDATE clubs SET kind = ?, writes = ? WHERE link = ?", (*in_the_store(way), link))
    store.close()
    app = create_app(night=night, db_path=path, calls=StandInCalls(), written=MadeWritten(), page=PAGE, **how)
    async with TestClient(TestServer(app)) as client:
        told = []
        for address in addresses or ("/", "/club", *(f"/c/{link}" for link in links), "/c/nobody-has-this"):
            answer = await client.get(address, headers={"Host": host})
            told.append((address, answer.status, await answer.text()))
    return links, told


async def test_every_page_has_the_same_lines_also_where_no_club_has_the_link(tmp_path, made_night):
    links, told = await pages(tmp_path, made_night, behind_a_proxy=True)
    assert [status for _, status, _ in told] == [200, 200, 200, 200, 200, 404]
    lines = [LINES.findall(text) for _, _, text in told]
    assert len(lines[0]) >= 6 and all(one == lines[0] for one in lines)
    head = told[0][2].split("</head>")[0]
    assert '<meta property="og:title" content="Shravan Smaran">' in head and f'<meta property="og:description" content="{SAYS}">' in head
    assert f'<meta property="og:image" content="https://{HOST}/page/preview.png">' in head


async def test_no_line_says_which_club_it_is(tmp_path, made_night):
    links, told = await pages(tmp_path, made_night)
    for _, _, text in told:
        assert "og:url" not in text and "canonical" not in text and "Friends of" not in text and "Asha" not in text
        assert not [link for link in links if link in text]


@pytest.mark.parametrize(("behind", "scheme"), [(True, "https"), (False, "http")])
def test_the_pictures_address_is_whole(behind, scheme):
    assert f'content="{scheme}://127.0.0.1:8810/page/preview.png"' in lines_of("127.0.0.1:8810", behind)
    assert f'content="{scheme}://[' not in lines_of("[::1]:8810", behind)


@pytest.mark.parametrize("host", ['evil"><script>', "a b", "", None, "a/b", "a@b", "ಅ.org", "x" * 300, "a\n"])
def test_a_host_that_is_none_leaves_the_pictures_lines_out_and_no_others(host):
    lines, whole = lines_of(host, True), lines_of(HOST, True)
    assert "image" not in lines and (not host or host not in lines)
    assert LINES.findall(lines) == [one for one in LINES.findall(whole) if "image" not in one] and SAYS in lines


async def test_the_picture_is_served_and_is_as_large_as_messengers_want_it(tmp_path, made_night):
    path = PAGE / "preview.png"
    picture = path.read_bytes()
    assert picture[:8] == b"\x89PNG\r\n\x1a\n" and struct.unpack(">II", picture[16:24]) == (1200, 630)
    assert len(picture) <= HEAVIEST
    assert 'property="og:image:width" content="1200"' in lines_of(HOST, True) and 'property="og:image:height" content="630"' in lines_of(HOST, True)
    app = create_app(night=made_night, db_path=tmp_path / "club.db", calls=StandInCalls(), written=MadeWritten(), page=PAGE)
    async with TestClient(TestServer(app)) as client:
        answer = await client.get("/page/preview.png")
        assert answer.status == 200 and answer.content_type == "image/png" and await answer.read() == picture
