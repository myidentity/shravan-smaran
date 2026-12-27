"""The price, the press, what the page is told while Sarvam reads and afterwards, and that nothing of the book stands in any log."""

import asyncio
import hashlib
import io
import json
import logging
import shutil
import time
from pathlib import Path

import pytest

from book.books import BOOKS
from book.cut import frozen_file, read_rows
from book.sarvam import Plain
from server.keeper import keepers_page
from server.limits import Limits
from tests.keeper_server import THE_WORD, a_keeper, let_in
from tests.made_scan import RIGHTS, a_pdf, name_of
from tests.made_third import three_books_in, together
from tests.server_web import running
from tests.stand_in import MadeDocAi, pages_read, refused
from tests.test_keeper_file import Desk
from worker.quiet_log import keep_words_out

PDF, NAME = a_pdf(5), name_of(a_pdf(5))
KOTI = BOOKS["koti_chennaya"]
KNOWN = KOTI.scanned.scan


async def over(desk, name=NAME):
    """Asks as the page does, until nobody sees to the job any more. Gives everything that was told."""
    told = []
    async with asyncio.timeout(5):
        while True:
            told.append((await desk.ask("GET", f"scan/{name}/job"))[1])
            if not (told[-1]["job"] or {}).get("under_way"):
                return told
            await asyncio.sleep(0.005)


@pytest.fixture
def sarvam():
    return MadeDocAi(pages_read(5))


@pytest.fixture
async def desk(tmp_path, made_night, sarvam):
    keeper = a_keeper(tmp_path, made_night, sarvam)
    async with running(tmp_path, made_night, keeper=keeper) as server:
        desk = Desk(server, keeper, await let_in(server))
        assert (await desk.brings(PDF))[1] == {"scan": NAME}
        yield desk


async def test_nothing_is_sent_before_the_press_and_it_must_name_the_price(desk, sarvam):
    for pressed in ({}, {"rupees": 2.5}, {"after": 0}, {"rupees": 2.0, "after": 0}, {"rupees": 0, "after": 0}):
        await desk.ask("POST", f"scan/{NAME}/read", json=pressed)
    await asyncio.sleep(0.05)
    assert sarvam.sent == [] and desk.keeper.ledger.spent() == 0.0
    status, told = await desk.ask("POST", f"scan/{NAME}/read", json={"rupees": 2.5, "after": 0})
    assert status == 200 and told["job"]["under_way"]
    await over(desk)
    assert len(sarvam.sent) == 1 and desk.keeper.ledger.spent() == 2.5


async def test_two_presses_at_once_are_one_job(desk, sarvam):
    press = {"rupees": 2.5, "after": 0}
    await asyncio.gather(*(desk.ask("POST", f"scan/{NAME}/read", json=press) for _ in range(5)))
    await over(desk)
    await desk.ask("POST", f"scan/{NAME}/read", json=press)
    await over(desk)
    assert len(sarvam.sent) == 1


async def test_while_sarvam_reads_the_page_is_told_what_is_true_and_nothing_more(desk, sarvam):
    sarvam.pending, sarvam.holds = 6, asyncio.Event()
    _, told = await desk.ask("POST", f"scan/{NAME}/read", json={"rupees": 2.5, "after": 0})
    assert told["job"] == {"under_way": True, "seconds": 0, "says": "The file is on its way to Sarvam.", "again": False}
    assert (await desk.ask("GET", f"scan/{NAME}"))[1]["job"]["under_way"]
    sarvam.holds.set()
    said = [one["job"]["says"] for one in await over(desk) if one["job"]]
    assert "Sarvam has the file. It says: pending." in said and not [one for one in said if "%" in one or " of " in one]


async def test_what_was_read_is_told_page_by_page_with_its_place_and_what_is_left_out(desk):
    await desk.ask("POST", f"scan/{NAME}/read", json={"rupees": 2.5, "after": 0})
    assert (await over(desk))[-1] == {"after": 1, "job": None}
    _, told = await desk.ask("GET", f"scan/{NAME}")
    reading, given = told["reading"], [json.loads(page) for page in pages_read(5).values()]
    assert [page["page"] for page in reading["pages"]] == [1, 2, 3, 4, 5]
    for page, its in zip(reading["pages"], given, strict=True):
        assert [(one["id"], one["text"], one["box"]) for one in page["blocks"]] == [(one["block_id"], one["text"], one["bbox_norm"]) for one in sorted(its["blocks"], key=lambda one: one["reading_order"])]
        for block, came in zip(page["blocks"], sorted(its["blocks"], key=lambda one: one["reading_order"]), strict=True):
            assert block["left_out"] == (came["layout_tag"] in ("header", "footer", "page-number"))
            assert block["unsure"] == (not block["left_out"] and came["confidence"] < 0.80) and (block["sure"] is None) == (not block["unsure"])
    assert (reading["blocks"], reading["kept"], reading["unsure"]) == (sum(len(page["blocks"]) for page in given), 24, 2)
    assert (reading["number"], reading["of"], reading["job"], reading["read_on"]) == (1, 1, "job-1", "27 December 2026, 08:25")
    first = reading["pages"][0]["blocks"]
    assert [(one["id"], one["sure"]) for one in first if one["unsure"]] == [("p1-b2", "0.75"), ("p1-b3", "0.75")] and first[-1]["left_out"] and first[-1]["sure"] is None


async def test_a_block_of_0_7996_is_marked_and_does_not_say_0_80_and_one_of_0_80_is_not_marked(desk, sarvam):
    page = json.loads(sarvam.pages[1])
    for block, sure in zip(page["blocks"], (0.7996, 0.80, 0.29, None, 1), strict=False):
        block["confidence"] = sure
    sarvam.pages[1] = json.dumps(page).encode()
    await desk.ask("POST", f"scan/{NAME}/read", json={"rupees": 2.5, "after": 0})
    await over(desk)
    blocks = (await desk.ask("GET", f"scan/{NAME}"))[1]["reading"]["pages"][0]["blocks"]
    assert [(one["unsure"], one["sure"]) for one in blocks[:5]] == [(True, "0.79"), (False, None), (True, "0.29"), (False, None), (False, None)]


async def test_a_file_that_was_read_before_opens_at_once_and_free_whoever_says_what_of_it(desk, sarvam):
    await desk.ask("POST", f"scan/{NAME}/read", json={"rupees": 2.5, "after": 0})
    await over(desk)
    assert (await desk.brings(PDF, (await desk.rights(name="The same one"))[1]["row"]))[1] == {"scan": NAME}
    _, told = await desk.ask("GET", f"scan/{NAME}")
    assert told["reading"]["number"] == 1 and told["row"]["name"] == "The same one" and len(sarvam.sent) == 1 and desk.keeper.ledger.spent() == 2.5


@pytest.mark.parametrize(("how", "said", "again"), [
    ("refused", "status 402). Nothing was read, and it cost nothing.", True), ("failed", "It says: failed. It counts as Rs 2.50", True), ("rejected", "It says: rejected. It counts as Rs 2.50", True),
    ("partially_completed", "Sarvam read 4 of the 5 pages. It counts as Rs 2.50", False), ("never", "It says: pending. Load this page again", False), ("no text", "its text did not come. Load this page again", False),
])  # fmt: skip
async def test_what_went_wrong_is_said_with_what_it_cost(desk, sarvam, how, said, again):
    if how == "refused":
        sarvam.breaks["parse"] = [refused(402)]
    elif how == "never":
        sarvam.pending = 10_000
        desk.keeper._desk._reader._too_long = 0.05
    elif how == "no text":
        sarvam.breaks["fetch"] = [refused(500)] * 3
        sarvam.breaks["get_download_url"] = [refused(500)] * 3
    else:
        sarvam.ends = how
    if how == "partially_completed":
        del sarvam.pages[3]
    await desk.ask("POST", f"scan/{NAME}/read", json={"rupees": 2.5, "after": 0})
    last = (await over(desk))[-1]["job"]
    assert said in last["says"] and last["again"] is again and not last["under_way"]


async def test_todays_rupees_are_said_when_they_are_used_up(tmp_path, made_night):
    keeper = a_keeper(tmp_path, made_night, most_a_day=2.49)
    async with running(tmp_path, made_night, keeper=keeper) as server:
        desk = Desk(server, keeper, await let_in(server))
        await desk.brings(PDF)
        status, told = await desk.ask("POST", f"scan/{NAME}/read", json={"rupees": 2.5, "after": 0})
        assert status == 409 and "Nothing was sent" in told["says"] and keeper.sarvam.sent == []


async def test_a_server_that_is_started_anew_sees_to_the_job_before_anybody_opens_the_page(tmp_path, made_night, sarvam):
    sarvam.pending = 10_000
    async with running(tmp_path, made_night, keeper=a_keeper(tmp_path, made_night, sarvam)) as server:
        kept = a_keeper(tmp_path, made_night, sarvam).scans  # the same folder, looked at from outside
        desk = Desk(server, None, await let_in(server))
        await desk.brings(PDF)
        await desk.ask("POST", f"scan/{NAME}/read", json={"rupees": 2.5, "after": 0})
        await asyncio.sleep(0.05)
        club = server.link, server.key
    assert kept.job(NAME, 1)["status"] == "pending" and not kept.has_reading(NAME, 1)
    sarvam.pending = 0
    async with running(tmp_path, made_night, keeper=a_keeper(tmp_path, made_night, sarvam), club=club):
        async with asyncio.timeout(3):
            while not kept.has_reading(NAME, 1):
                await asyncio.sleep(0.01)
    assert len(sarvam.sent) == 1


async def test_the_program_gives_the_reading_of_scans_its_own_rupees_a_day(tmp_path, made_night, monkeypatch):
    monkeypatch.setattr("server.keeper.LEDGER", tmp_path / "ledger.jsonl")
    scans = a_keeper(tmp_path, made_night).scans
    with scans.coming() as path:
        path.write_bytes(PDF)
        scans.keep(path, hashlib.sha256(PDF).hexdigest(), {"name": "x", "writer": "y", "language": "kn"}, 5)
    about = {"key": "no-key", "night": made_night, "limit": 100.0, "clock": time.time, "behind_a_proxy": False, "scans": scans}
    keeper = keepers_page(THE_WORD, limits=Limits(rupees_for_scans=2.4), **about)
    with pytest.raises(Plain, match="Rs 2.40"):
        keeper._desk._reader.press(NAME, 2.5, 0)
    assert keepers_page(None, limits=Limits(), **about) is None and not (tmp_path / "ledger.jsonl").exists()


# The scan of the book that stands on the shelf


@pytest.fixture(scope="module")
def three_books(tmp_path_factory):
    return together(*three_books_in(tmp_path_factory.mktemp("three")))


@pytest.fixture
def its_scan(tmp_path):
    """A folder that is called as the true scan is: what the page knows the book by is that name, and the name is made of the bytes. The reading is that of its first five pages."""
    there = tmp_path / "scans" / KNOWN
    (there / "read").mkdir(parents=True)
    for number in range(1, 6):
        shutil.copy(KOTI.folder / "source" / f"page_{number:03d}.json", there / "read")
    (there / "scan.pdf").write_bytes(PDF)
    (there / "row.json").write_text(json.dumps({"row": {"name": "x", "writer": "y", "language": "kn"}, "pages": 5, "bytes": len(PDF)}))
    return there


async def test_the_page_knows_this_very_file_and_its_book_is_on_the_shelf(tmp_path, three_books, its_scan):
    keeper = a_keeper(tmp_path, three_books)
    async with running(tmp_path, three_books, keeper=keeper) as server:
        _, told = await Desk(server, keeper, await let_in(server)).ask("GET", f"scan/{KNOWN}")
    book, lines = told["book"], read_rows(frozen_file(1, KOTI).read_text(encoding="utf-8"))
    assert (book["name"], book["opens"]) == ("Koti Chennaya", "/#book-koti_chennaya")
    assert {one["number"]: one["text"] for one in book["cut"]["lines"]} == lines and len(lines) == 88
    assert book["cut"]["lines"][0]["block"] == "p1-b4" and book["cut"]["lines"][-1]["block"] == "p5-b5"
    assert (len(book["cut"]["joined"]), len(book["cut"]["put_right"]), book["cut"]["called"]) == (16, 9, "Deyi’s medicine")
    assert told["reading"]["job"] is None and told["reading"]["number"] == 1 and told["job"] is None and told["after"] == 1, "read once, before this page was there"


async def test_a_book_that_cannot_be_opened_here_is_not_said_to_open(tmp_path, made_night, its_scan):
    keeper = a_keeper(tmp_path, together(made_night))
    async with running(tmp_path, made_night, keeper=keeper) as server:
        _, told = await Desk(server, keeper, await let_in(server)).ask("GET", f"scan/{KNOWN}")
    assert told["book"]["opens"] is None and told["book"]["minutes"] is None


async def test_a_scan_whose_rights_nobody_said_here_is_not_there(tmp_path, made_night, its_scan):
    (its_scan / "row.json").unlink()
    keeper = a_keeper(tmp_path, made_night)
    async with running(tmp_path, made_night, keeper=keeper) as server:
        desk = Desk(server, keeper, await let_in(server))
        for road, method in (("", "GET"), ("/job", "GET"), ("/page/1.webp", "GET"), ("/read", "POST")):
            assert (await desk.ask(method, f"scan/{KNOWN}{road}", **({"json": {"rupees": 2.5, "after": 1}} if method == "POST" else {})))[0] == 404


# The log


async def test_after_a_whole_walk_neither_the_word_nor_anything_of_the_book_stands_in_a_log_a_file_or_an_answer(tmp_path, made_night, sarvam):
    """Every line of every logger, down to the smallest; every file that was written; every answer that came."""
    lines = io.StringIO()
    handler, root = logging.StreamHandler(lines), logging.getLogger()
    handler.setLevel(logging.DEBUG)
    level = root.level
    root.addHandler(handler)
    root.setLevel(logging.DEBUG)
    try:
        keep_words_out([handler])
        note = logging.getLogger("server.keeper_desk").info
        keeper, answers = a_keeper(tmp_path, made_night, sarvam, note=note), []
        async with running(tmp_path, made_night, keeper=keeper) as server:
            for wrong in (THE_WORD, f"{THE_WORD}x"):
                async with server.http.get(f"{server.address}/keeper/{wrong}", allow_redirects=False) as answer:
                    answers += [str(answer.headers).encode(), await answer.read()]
            desk = Desk(server, keeper, await let_in(server))
            for address in ("rights", "none", ""):
                answers.append(json.dumps((await desk.ask("GET", address))[1], default=str).encode())
            await desk.rights(died="1966")
            await desk.brings(b"no pdf")
            await desk.brings(PDF)
            sarvam.breaks["parse"] = [refused(400)]
            for after in (0, 1):
                answers.append(json.dumps((await desk.ask("POST", f"scan/{NAME}/read", json={"rupees": 2.5, "after": after}))[1]).encode())
                await over(desk)
            answers += [json.dumps((await desk.ask("GET", f"scan/{NAME}"))[1], ensure_ascii=False).encode(), (await desk.ask("GET", f"scan/{NAME}/page/1.webp"))[1]]
    finally:
        root.removeHandler(handler)
        root.setLevel(level)
    log = lines.getvalue()
    assert f"scan {NAME}: brought, 5 pages, {len(PDF)} bytes" in log and f"scan {NAME}: reading 2 is completed, 5 pages with" in log
    first_words = json.loads(sarvam.pages[1])["blocks"][3]["text"].split()[0]
    of_the_book = [THE_WORD, *(value for field, value in RIGHTS.items() if field not in ("language", "died")), "Panje", "Koti", first_words, "a-secret"]
    assert [word for word in of_the_book if word in log] == [] and log.isascii()
    files = [one for one in tmp_path.rglob("*") if one.is_file()]
    assert len(files) > 8 and [one for one in files if THE_WORD.encode() in one.read_bytes()] == []
    assert len(answers) == 11 and [one for one in answers if THE_WORD.encode() in one] == []
    assert "Traceback" not in log and Path(tmp_path / "ledger.jsonl").read_text().count("Panje") == 0
