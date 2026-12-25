"""Nobody's words in a log: what a kit writes into the log is let through only as a place and a kind."""

import io
import logging

import pytest

from worker.quiet_log import KITS, keep_words_out

SECRET = "zibbledorf"


@pytest.fixture
def lines():
    """A handler at the root, as a job's process has one; gives back what was written to it."""
    root, written = logging.getLogger(), io.StringIO()
    handler, level = logging.StreamHandler(written), root.level
    layout = "%(levelname)s %(name)s %(message)s %(extra_words)s"
    handler.setFormatter(logging.Formatter(layout, defaults={"extra_words": "-"}))
    root.addHandler(handler)
    root.setLevel(logging.DEBUG)
    levels = {name: logging.getLogger(name).level for name in KITS}
    keep_words_out([handler])
    yield written
    root.removeHandler(handler)
    root.setLevel(level)
    for name, before in levels.items():
        logging.getLogger(name).setLevel(before)


@pytest.mark.parametrize("name", [*KITS, "livekit.plugins.sarvam.SpeechStream", "somebody.else"])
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


@pytest.mark.parametrize("name", ["worker.talk", "server.live"])
def test_our_own_lines_are_written_as_they_are(lines, name):
    logging.getLogger(name).warning("question %s failed: %s", 7, "KeyError")
    assert "question 7 failed: KeyError" in lines.getvalue()


def test_asked_twice_it_stands_there_once():
    handler = logging.StreamHandler(io.StringIO())
    levels = {name: logging.getLogger(name).level for name in KITS}
    keep_words_out([handler])
    keep_words_out([handler])
    for name, before in levels.items():
        logging.getLogger(name).setLevel(before)
    assert len(handler.filters) == 1
