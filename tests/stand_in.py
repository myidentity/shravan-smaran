"""A stand-in for Sarvam's client: it records what it is asked and answers from a list. No test is paid."""

import base64
import io
import json
import wave
import zipfile
from pathlib import Path
from types import SimpleNamespace

import httpx
from sarvamai.core.api_error import ApiError

READING = Path(__file__).parent.parent / "book" / "koti_chennaya" / "source"


def wav_bytes(seconds=0.5, rate=24000):
    """A silent WAV of the given length, as Sarvam would return one."""
    buffer = io.BytesIO()
    with wave.open(buffer, "wb") as sound:
        sound.setnchannels(1)
        sound.setsampwidth(2)
        sound.setframerate(rate)
        sound.writeframes(b"\x00\x00" * int(seconds * rate))
    return buffer.getvalue()


def spoken(sound=None):
    """What the kit returns for a text-to-speech request."""
    encoded = base64.b64encode(sound if sound is not None else wav_bytes()).decode("ascii")
    return SimpleNamespace(request_id="stand-in", audios=[encoded])


def written(text, tokens_in=100, tokens_out=20, finish="stop"):
    """What the kit returns for a chat request."""
    message = SimpleNamespace(role="assistant", content=text)
    usage = SimpleNamespace(prompt_tokens=tokens_in, completion_tokens=tokens_out)
    return SimpleNamespace(choices=[SimpleNamespace(message=message, finish_reason=finish)], usage=usage)


def refused(status=429):
    return ApiError(status_code=status, body={"error": {"message": "Rate limit exceeded"}})


class StandIn:
    """Answers each call with the next item of `answers`; an exception in the list is raised."""

    def __init__(self, answers):
        self.answers = list(answers)
        self.calls = []
        self.text_to_speech = SimpleNamespace(convert=self._answer)
        self.chat = SimpleNamespace(completions=self._answer)

    def _answer(self, **request):
        self.calls.append(request)
        answer = self.answers.pop(0)
        if isinstance(answer, Exception):
            raise answer
        return answer


def never_called(env):
    raise AssertionError("a client was made although nothing may be sent")


def pages_read(many):
    """{the number of a page: what Sarvam says of it, as bytes}: the five pages of "Koti Chennaya" that lie in the repository, over and over, each under its own number."""
    pages = {}
    for number in range(1, many + 1):
        page = json.loads((READING / f"page_{(number - 1) % 5 + 1:03d}.json").read_text(encoding="utf-8"))
        blocks = [block | {"block_id": f"p{number}-{block['block_id'].split('-')[1]}"} for block in page["blocks"]]
        pages[number] = json.dumps(page | {"page_num": number, "blocks": blocks}, ensure_ascii=False, separators=(",", ":")).encode()
    return pages


def packed(pages):
    """The ZIP that holds a reading, in the shape in which it came: a folder with the file's name, the whole text, and a file for each page."""
    came = io.BytesIO()
    with zipfile.ZipFile(came, "w", zipfile.ZIP_DEFLATED) as there:
        there.writestr("manifest.json", "{}")
        there.writestr("scan/scan.md", "the whole text")
        for number, page in pages.items():
            there.writestr(f"scan/metadata/page_{number:03d}.json", page)
    return came.getvalue()


class MadeDocAi:
    """Sarvam's Document AI as it answered on 27 December 2026: "pending", and seconds later "completed". A test sets how it ends (`ends`), how often it says "pending" first, what of it breaks (each
    of the lists is emptied from its front, an error in it is raised), and with `holds` that no answer to the sending comes until it is set. The same key gives the same job."""

    def __init__(self, pages=None, pending=1, ends="completed"):
        self.pages, self.pending, self.ends = pages or {}, pending, ends
        self.sent, self.jobs, self.looks, self.fetches = [], {}, 0, 0  # each `parse` as it was asked; {key: job}; how often the job was looked at, and its ZIP fetched
        self.breaks = {"parse": [], "get_status": [], "get_download_url": [], "fetch": []}
        self.holds = None
        self.lost = False  # Sarvam makes the job, and its answer never comes

    def _breaks(self, what):
        if self.breaks[what] and (problem := self.breaks[what].pop(0)):
            raise problem

    async def parse(self, *, file, idempotency_key, **asked):
        [(name, content, kind)] = file
        self.sent.append({"name": name, "bytes": content.read(), "kind": kind, "key": idempotency_key, **asked})
        if self.holds:
            await self.holds.wait()
        self._breaks("parse")
        job = self.jobs.setdefault(idempotency_key, f"job-{len(self.jobs) + 1}")
        if self.lost:
            raise httpx.ReadTimeout("no answer")
        return SimpleNamespace(job_id=job, status="pending", run_id="run-1")

    async def get_status(self, job_id, request_options=None):
        assert job_id in self.jobs.values()
        self.looks += 1
        self._breaks("get_status")
        over = self.looks > self.pending
        usage = SimpleNamespace(pages_succeeded=len(self.pages) if over and "completed" in self.ends else 0)
        return SimpleNamespace(job_id=job_id, status=self.ends if over else "pending", usage=usage, pipeline="digitise")

    async def get_download_url(self, job_id, request_options=None):
        self._breaks("get_download_url")
        return SimpleNamespace(method="GET", url="https://files.test/what-was-read.zip?signed=a-secret", headers={}, expires_at="soon")

    async def fetch(self, address):
        assert address.url.startswith("https://files.test/")
        self.fetches += 1
        self._breaks("fetch")
        return packed(self.pages)
