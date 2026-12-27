"""The one road to Sarvam's Document AI, with a made-up Sarvam that answers as the true one did: what is sent and when, what a job becomes, and what it costs."""

import asyncio
import hashlib
import json
from datetime import datetime

import httpx
import pytest
from aiohttp import web
from sarvamai import AsyncSarvamAI

from book.day import INDIA
from book.ledger import Ledger
from book.prices import scan_cost
from book.read_scan import A_KEY_HOLDS, ScanReader, fetched, pages_of
from book.sarvam import NOT_UNDERSTOOD, Plain
from book.scans import Scans
from tests.made_scan import RIGHTS, a_pdf, name_of
from tests.stand_in import MadeDocAi, packed, pages_read, refused
from worker.asking import asked

PAGES = 5
COST = 2.50
PDF = a_pdf(PAGES)
NAME = name_of(PDF)
NOON = datetime(2026, 12, 27, 12, tzinfo=INDIA).timestamp()


class Kept:
    """A scan that has been brought, a ledger, and a road for each server that is started on them."""

    def __init__(self, folder, pages=PAGES, **about):
        self.scans, self.ledger = Scans(folder / "scans"), Ledger(folder / "ledger.jsonl", limit=100.0)
        with self.scans.coming() as path:
            path.write_bytes(PDF)
            self.scans.keep(path, hashlib.sha256(PDF).hexdigest(), {**RIGHTS, "died": 1937}, pages)
        self.sarvam = MadeDocAi(pages_read(PAGES), **about)
        self.now, self.notes = NOON, []

    def reader(self, most_a_day=20.0, **more):
        client = type("Client", (), {"doc_ai": self.sarvam})()
        times = {"every": 0.01, "too_long": 1.0, "once_more": (0.01, 0.01)} | more
        return ScanReader(client, asked, self.scans, self.ledger, most_a_day, lambda: self.now, self._note, self.sarvam.fetch, **times)

    def _note(self, words, *numbers):
        self.notes.append(words % numbers)

    def job(self, number=1):
        return self.scans.job(NAME, number)

    def rows(self):
        path = self.ledger.path
        return [json.loads(row) for row in path.read_text().splitlines()] if path.exists() else []


@pytest.fixture
def kept(tmp_path):
    return Kept(tmp_path)


async def ends(reader):
    async with asyncio.timeout(5):
        while reader.is_under_way(NAME):
            await asyncio.sleep(0.005)


async def test_a_page_costs_fifty_paise():
    assert scan_cost(1) == 0.50 and scan_cost(20) == 10.0


async def test_one_press_is_one_job_and_its_reading_is_kept_letter_for_letter(kept):
    reader = kept.reader()
    assert kept.sarvam.sent == [] and kept.rows() == []
    reader.press(NAME, COST, 0)
    await ends(reader)
    [sent] = kept.sarvam.sent
    assert {name: sent[name] for name in ("name", "bytes", "kind", "language", "output_format", "content_type")} == {
        "name": "scan.pdf", "bytes": PDF, "kind": "application/pdf", "language": "kn-IN", "output_format": "md", "content_type": "printed"}  # fmt: skip
    assert "model" not in sent and sent["request_options"]["max_retries"] == 0
    there = kept.scans.folder / NAME / "read"
    assert {one.name: one.read_bytes() for one in there.iterdir()} == {f"page_{number:03d}.json": page for number, page in pages_read(PAGES).items()}
    assert (kept.job()["status"], kept.job()["read"], kept.job()["job"], kept.job()["paid"]) == ("completed", 5, "job-1", COST)


async def test_it_stands_in_the_ledger_before_it_is_sent_and_takes_nothing_from_the_readers(kept):
    kept.sarvam.holds = asyncio.Event()
    reader = kept.reader()
    reader.press(NAME, COST, 0)
    await asyncio.sleep(0.05)
    [row] = kept.rows()
    assert (row["amount"], row["rupees"], row["product"]) == ("on its way", COST, "sarvam-vision") and "day" not in row
    kept.sarvam.holds.set()
    await ends(reader)
    first, last = kept.rows()
    assert last["amount"] == "completed, 5 of 5 pages" and last["rupees"] == COST and last["scans"] == first["scans"] == "2026-12-27"
    sums = kept.ledger.sums()
    assert (sums.of(), sums.of(scans="2026-12-27"), sums.of("2026-12-27")) == (COST, COST, 0.0)


async def test_its_key_is_written_before_it_is_sent_and_its_number_before_anything_more(kept):
    seen = []
    for name in ("parse", "get_status"):
        real = getattr(kept.sarvam, name)

        async def look(*given, real=real, name=name, **more):
            seen.append((name, dict(kept.job())))
            return await real(*given, **more)

        setattr(kept.sarvam, name, look)
    reader = kept.reader()
    reader.press(NAME, COST, 0)
    await ends(reader)
    assert seen[0][0] == "parse" and seen[0][1]["key"] == kept.sarvam.sent[0]["key"] and "job" not in seen[0][1]
    assert seen[1][0] == "get_status" and seen[1][1]["job"] == "job-1"


async def test_two_presses_are_one_job_also_when_the_first_is_over_by_then(kept):
    reader = kept.reader()
    reader.press(NAME, COST, 0)
    reader.press(NAME, COST, 0)
    await asyncio.sleep(0)
    reader.press(NAME, COST, 0)
    await ends(reader)
    reader.press(NAME, COST, 0)
    await ends(reader)
    assert len(kept.sarvam.sent) == 1 and kept.ledger.spent() == COST


async def test_a_press_that_names_another_price_sends_nothing(kept):
    reader = kept.reader()
    for price in (0, None, 2.0, "2.50"):
        with pytest.raises(Plain, match="Rs 2.50"):
            reader.press(NAME, price, 0)
    assert kept.sarvam.sent == [] and kept.rows() == []


async def test_read_again_lies_beside_the_first_which_is_never_touched(kept):
    reader = kept.reader()
    reader.press(NAME, COST, 0)
    await ends(reader)
    first = {one: one.read_bytes() for one in (kept.scans.folder / NAME / "read").iterdir()}
    kept.sarvam.pages = {number: page.replace("ಬಹು".encode(), "ಬಾಹು".encode()) for number, page in kept.sarvam.pages.items()}
    kept.now += 86_400
    reader.press(NAME, COST, 1)
    await ends(reader)
    assert {one: one.read_bytes() for one in first} == first
    assert kept.scans.newest(NAME) == 2 and "ಬಾಹು" in json.dumps(kept.scans.reading(NAME, 2), ensure_ascii=False)
    assert (kept.job(1)["job"], kept.job(2)["job"]) == ("job-1", "job-2") and kept.job(2)["asked"] - kept.job(1)["asked"] == 86_400
    assert [one["key"] for one in kept.sarvam.sent] == [kept.job(1)["key"], kept.job(2)["key"]] and kept.job(1)["key"] != kept.job(2)["key"]


@pytest.mark.parametrize("when", ["before Sarvam answered", "while Sarvam reads", "before the text came"])
async def test_a_restart_between_makes_no_second_job_and_no_second_row(kept, when):
    if when == "before Sarvam answered":
        kept.sarvam.holds = asyncio.Event()
    elif when == "while Sarvam reads":
        kept.sarvam.pending = 10_000
    else:
        kept.sarvam.breaks["fetch"] = [httpx_plain()] * 3
    reader = kept.reader()
    reader.press(NAME, COST, 0)
    await asyncio.sleep(0.1)
    await reader.close()
    assert not kept.scans.has_reading(NAME, 1)
    kept.sarvam.holds, kept.sarvam.pending, kept.sarvam.lost = None, 1, False
    again = kept.reader()
    again.take_up()
    await ends(again)
    assert kept.scans.has_reading(NAME, 1) and kept.job()["status"] == "completed" and kept.scans.attempts(NAME) == [1]
    assert len(kept.sarvam.jobs) == 1 and len({one["key"] for one in kept.sarvam.sent}) == 1
    assert kept.ledger.spent() == COST and len([row for row in kept.rows() if row["amount"] == "on its way"]) == 1
    if when != "before Sarvam answered":
        assert len(kept.sarvam.sent) == 1, "the job is asked about, not sent anew"


def httpx_plain():
    return Plain("What Sarvam read did not come (ReadTimeout).")


async def test_an_answer_that_was_lost_is_asked_for_under_the_same_key(kept):
    kept.sarvam.lost = True
    kept.sarvam.breaks["parse"] = [None, None, None]
    reader = kept.reader()
    reader.press(NAME, COST, 0)
    await asyncio.sleep(0.005)
    kept.sarvam.lost = False
    await ends(reader)
    assert len(kept.sarvam.jobs) == 1 and kept.scans.has_reading(NAME, 1) and kept.ledger.spent() == COST


async def test_after_an_hour_a_file_without_a_number_is_not_sent_again_by_itself(kept):
    kept.sarvam.lost = True
    reader = kept.reader()
    reader.press(NAME, COST, 0)
    await ends(reader)
    many = len(kept.sarvam.sent)
    assert many == 3 and kept.job()["status"] == "asked" and kept.ledger.spent() == COST, "Sarvam may have read it: it counts"
    kept.now += A_KEY_HOLDS
    kept.reader().take_up()
    await asyncio.sleep(0.05)
    assert len(kept.sarvam.sent) == many


@pytest.mark.parametrize("status", [400, 402, 403, 413])
async def test_what_sarvam_refuses_costs_nothing_and_is_said(kept, status):
    kept.sarvam.breaks["parse"] = [refused(status)]
    reader = kept.reader()
    reader.press(NAME, COST, 0)
    await ends(reader)
    assert len(kept.sarvam.sent) == 1 and kept.ledger.spent() == 0.0
    assert kept.job()["status"] == "refused" and str(status) in kept.job()["why"] and kept.job()["paid"] == 0.0
    reader.look_again(NAME)
    assert not reader.is_under_way(NAME), "nothing is asked again by itself"
    reader.press(NAME, COST, 1)
    await ends(reader)
    assert kept.scans.has_reading(NAME, 2) and kept.ledger.spent() == COST


async def test_after_a_429_the_whole_file_goes_once_more(kept):
    kept.sarvam.breaks["parse"] = [refused(429)]
    reader = kept.reader()
    reader.press(NAME, COST, 0)
    await ends(reader)
    assert [one["bytes"] for one in kept.sarvam.sent] == [PDF, PDF] and len(kept.sarvam.jobs) == 1 and kept.scans.has_reading(NAME, 1)


async def test_a_429_that_does_not_end_costs_nothing(kept):
    kept.sarvam.breaks["parse"] = [refused(429)] * 2
    reader = kept.reader()
    reader.press(NAME, COST, 0)
    await ends(reader)
    assert kept.job()["status"] == "refused" and kept.ledger.spent() == 0.0


@pytest.mark.parametrize("end", ["failed", "rejected"])
async def test_a_job_that_failed_has_no_reading_and_counts_at_the_most_it_can_cost(kept, end):
    kept.sarvam.ends = end
    reader = kept.reader()
    reader.press(NAME, COST, 0)
    await ends(reader)
    assert kept.job()["status"] == end and kept.scans.newest(NAME) is None and kept.sarvam.fetches == 0
    assert kept.ledger.spent() == COST and kept.rows()[-1]["amount"] == f"{end}, 0 of 5 pages"


async def test_a_job_that_was_half_done_keeps_what_came_and_says_how_much(kept):
    kept.sarvam.ends = "partially_completed"
    kept.sarvam.pages = {number: page for number, page in kept.sarvam.pages.items() if number != 3}
    reader = kept.reader()
    reader.press(NAME, COST, 0)
    await ends(reader)
    assert [page["page_num"] for page in kept.scans.reading(NAME, 1)] == [1, 2, 4, 5]
    assert (kept.job()["status"], kept.job()["read"], kept.job()["pages"], kept.ledger.spent()) == ("partially_completed", 4, 5, COST)


async def test_a_job_that_never_ends_is_left_and_can_be_asked_about_again_for_nothing(kept):
    kept.sarvam.pending = 10_000
    reader = kept.reader(too_long=0.05)
    reader.press(NAME, COST, 0)
    await ends(reader)
    assert kept.job()["status"] == "pending" and kept.scans.newest(NAME) is None and kept.ledger.spent() == COST
    kept.sarvam.pending = 1
    reader.press(NAME, COST, 1)
    await ends(reader)
    assert kept.scans.has_reading(NAME, 1) and len(kept.sarvam.sent) == 1 and kept.ledger.spent() == COST


async def test_a_look_that_fails_is_taken_again(kept):
    kept.sarvam.breaks["get_status"] = [refused(500), httpx.ReadTimeout("no answer"), refused(404)]
    reader = kept.reader()
    reader.press(NAME, COST, 0)
    await ends(reader)
    assert kept.scans.has_reading(NAME, 1)


async def test_a_text_that_does_not_come_is_paid_all_the_same_and_is_fetched_later(kept):
    kept.sarvam.breaks["get_download_url"] = [refused(404), refused(409), refused(404)]
    reader = kept.reader()
    reader.press(NAME, COST, 0)
    await ends(reader)
    assert kept.job()["status"] == "completed" and not kept.scans.has_reading(NAME, 1) and kept.ledger.spent() == COST
    reader.look_again(NAME)
    await ends(reader)
    assert kept.scans.has_reading(NAME, 1) and kept.ledger.spent() == COST and len(kept.sarvam.sent) == 1


async def test_what_a_day_may_cost_is_never_passed(tmp_path):
    kept = Kept(tmp_path, pages=20)
    reader = kept.reader()
    for number in (0, 1):
        reader.press(NAME, 10.0, number)
        await ends(reader)
    assert kept.ledger.spent() == 20.0
    with pytest.raises(Plain, match="Rs 20.00"):
        reader.press(NAME, 10.0, 2)
    assert len(kept.sarvam.sent) == 2 and kept.scans.attempts(NAME) == [1, 2]
    kept.now += 86_400
    reader.press(NAME, 10.0, 2)
    await ends(reader)
    assert len(kept.sarvam.sent) == 3


async def test_what_everything_may_cost_is_never_passed(kept):
    kept.ledger.limit = COST - 0.01
    with pytest.raises(Plain, match="limit"):
        kept.reader().press(NAME, COST, 0)
    assert kept.sarvam.sent == [] and kept.job() is None


async def test_the_log_is_told_numbers_and_nothing_of_the_text(kept):
    reader = kept.reader()
    reader.press(NAME, COST, 0)
    await ends(reader)
    [line] = kept.notes
    assert line.startswith(f"scan {NAME}: reading 1 is completed, 5 pages with ") and line.isascii()


async def test_sarvams_own_kit_sends_the_whole_file_and_these_words(kept):
    """The kit is the true one here, and a server of ours stands where Sarvam's is."""
    came = {}

    async def parse(request):
        form = await request.post()
        came.update({name: form[name] if name != "file" else (form[name].filename, form[name].content_type, form[name].file.read()) for name in form})
        came["key"] = request.headers["Idempotency-Key"]
        return web.json_response({"job_id": "job-9", "status": "pending", "run_id": "run-9"}, status=201)

    app = web.Application()
    app.router.add_post("/{road:.*}", parse)
    runner = web.AppRunner(app)
    await runner.setup()
    site = web.TCPSite(runner, "127.0.0.1", 0)
    await site.start()
    port = site._server.sockets[0].getsockname()[1]
    environment = type("Here", (), {"base": f"http://127.0.0.1:{port}", "production": f"http://127.0.0.1:{port}"})()
    kit = AsyncSarvamAI(api_subscription_key="no-key", environment=environment)
    sent = await ScanReader(kit, asked, kept.scans, kept.ledger, 20.0, lambda: kept.now)._send(NAME, {"key": "our-key", "language": "kn"})
    await runner.cleanup()
    assert sent.job_id == "job-9"
    assert came == {"file": ("scan.pdf", "application/pdf", PDF), "language": "kn-IN", "output_format": "md", "content_type": "printed", "key": "our-key"}


# What came back


def test_of_the_zip_only_the_files_of_the_pages_are_taken():
    pages = pages_read(2)
    assert pages_of(packed(pages), 2) == pages


@pytest.mark.parametrize("came", [b"", b"no zip", packed({}), packed({3: pages_read(1)[1]}), packed({1: b"{}"}), packed({1: b"[]"}), packed({1: b'{"blocks": [{"text": "a"}]}'}), packed({1: b"\xff"})])
def test_what_is_in_another_shape_is_refused_whole(came):
    with pytest.raises(Plain, match=NOT_UNDERSTOOD):
        pages_of(came, 2)


async def test_the_address_of_the_zip_is_asked_without_our_key():
    seen = []

    def answers(request):
        seen.append(request)
        return httpx.Response(200, content=b"a zip")

    address = await MadeDocAi().get_download_url("job")
    assert await fetched(address, httpx.MockTransport(answers)) == b"a zip"
    [request] = seen
    assert not [name for name in request.headers if "key" in name or name == "authorization"]
    address.url = address.url.replace("https", "http")
    with pytest.raises(Plain):
        await fetched(address, httpx.MockTransport(answers))
    assert len(seen) == 1


async def test_an_address_that_answers_with_an_error_gives_nothing():
    with pytest.raises(Plain, match="did not come"):
        await fetched(await MadeDocAi().get_download_url("job"), httpx.MockTransport(lambda request: httpx.Response(403)))
