"""Nobody's words in a log: what a kit writes into the log is let through only as a place and a kind."""

import io
import logging

import pytest

from worker.quiet_log import keep_words_out

SECRET = "zibbledorf"


@pytest.fixture
def lines():
    """A handler at the root, as a job's process has one; gives back what was written to it."""
    root, written = logging.getLogger(), io.StringIO()
    handler, level = logging.StreamHandler(written), root.level
    handler.setFormatter(logging.Formatter("%(levelname)s %(name)s %(message)s %(extra_words)s", defaults={"extra_words": "-"}))
    root.addHandler(handler)
    root.setLevel(logging.DEBUG)
    levels = {name: logging.getLogger(name).level for name in ("livekit", "livekit.agents", "livekit.plugins.sarvam", "httpx", "asyncio")}
    keep_words_out([handler])
    yield written
    root.removeHandler(handler)
    root.setLevel(level)
    for name, before in levels.items():
        logging.getLogger(name).setLevel(before)


@pytest.mark.parametrize("name", ["livekit.agents", "livekit.plugins.sarvam", "livekit.plugins.sarvam.SpeechStream", "asyncio", "httpx", "sarvamai"])
def test_a_kits_words_are_not_written(lines, name):
    log = logging.getLogger(name)
    log.debug("heard %s", SECRET)
    log.info(f"heard {SECRET}")
    log.warning("heard %s", SECRET, extra={"extra_words": SECRET})
    try:
        raise ConnectionError(f"Raw server message: {SECRET}")
    except ConnectionError:
        log.exception(f"broken {SECRET}", stack_info=True)
    written = lines.getvalue()
    assert SECRET not in written
    assert "test_worker_quiet_log" in written and "ConnectionError" in written


def test_the_workers_own_lines_are_written_as_they_are(lines):
    logging.getLogger("worker.talk").warning("question %s failed: %s", 7, "KeyError")
    assert "question 7 failed: KeyError" in lines.getvalue()
