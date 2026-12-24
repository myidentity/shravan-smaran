"""The ear and the voice through LiveKit's own Sarvam plugin, against a made-up Sarvam on this machine. Nothing is paid."""

import io
import json
import logging

import aiohttp
import pytest

from tests.worker_made_up_sarvam import SECRET, SILENCE, made_up, until  # noqa: F401 (made_up is a fixture)
from tests.worker_stand_ins import Loudspeaker, purse_in
from worker import ear, voice
from worker.quiet_log import WithoutWords


@pytest.fixture
def log():
    """Everything that would be written, with every field of every record, at the lowest level."""
    class All(logging.Formatter):
        def format(self, record):
            return super().format(record) + repr(vars(record))

    root, written = logging.getLogger(), io.StringIO()
    handler, before = logging.StreamHandler(written), root.level
    handler.setFormatter(All())
    handler.addFilter(WithoutWords())
    root.addHandler(handler)
    root.setLevel(logging.DEBUG)
    yield written
    root.setLevel(before)
    root.removeHandler(handler)


class Hearer:
    def __init__(self):
        self.told = []

    def __getattr__(self, name):
        return lambda *words: self.told.append((name, *words))


async def test_the_ear_hears_from_the_first_frame_with_the_books_names(made_up, tmp_path, log):
    hearer = Hearer()
    hearing = ear.Ear(lambda: ear.Listening("kn", ["ಶ್ಯಾಮ", "ಆಯಿ"]), purse_in(tmp_path), hearer)
    for _ in range(20):
        hearing.push(SILENCE)
    await until(lambda: ("ear_open",) in hearer.told)
    hearing.flush()
    ended = ("speech_ended", ear.NOTICES_AFTER)
    await until(lambda: ended in hearer.told)
    assert hearer.told == [("ear_open",), ("speech_began",), ("words", f"What is the {SECRET}?"), ended]
    assert made_up.audio_seconds == pytest.approx(1.0) and made_up.flushes == 1
    asked = [made_up.asked[name] for name in ("model", "language-code", "sample_rate")]
    assert asked == ["saaras:v4", "kn-IN", "16000"] and json.loads(made_up.asked["keyterms"]) == ["ಶ್ಯಾಮ", "ಆಯಿ"]
    await hearing.close()
    await until(lambda: made_up.open == 0)
    assert SECRET not in log.getvalue() and "ಶ್ಯಾಮ" not in log.getvalue()


async def test_an_ear_that_breaks_puts_no_word_into_the_log(made_up, tmp_path, log):
    made_up.breaks = True
    hearer = Hearer()
    hearing = ear.Ear(lambda: ear.Listening("en", []), purse_in(tmp_path), hearer)
    for connection in range(1, ear.TRIES + 1):
        await until(lambda: hearer.told.count(("ear_open",)) == connection)
        hearing.flush()
    await until(lambda: ("ear_lost",) in hearer.told)
    assert SECRET not in log.getvalue() and "APIStatusError" in log.getvalue()


async def test_the_voice_says_the_text_in_svarams_voice_and_puts_no_word_into_the_log(made_up, tmp_path, log):
    async with aiohttp.ClientSession() as http:
        synthesis = voice.SarvamVoice(http)
        frames = [frame async for frame in synthesis(f"The {SECRET} is a well. It is very deep.", "kn")]
        await synthesis.close()
    assert sum(frame.duration for frame in frames) == pytest.approx(1.0, abs=0.1)
    assert {frame.sample_rate for frame in frames} == {24_000}
    assert " ".join(made_up.texts) == f"The {SECRET} is a well. It is very deep."
    asked = [made_up.config[name] for name in ("speaker", "model", "target_language_code")]
    assert asked == ["aparna_en_companion", "bulbul:v4-flash", "kn-IN"]
    assert SECRET not in log.getvalue()


async def test_a_voice_that_breaks_fails_plainly_and_puts_no_word_into_the_log(made_up, tmp_path, log):
    made_up.breaks = True
    async with aiohttp.ClientSession() as http:
        synthesis = voice.SarvamVoice(http)
        says = voice.Voice(purse_in(tmp_path), synthesis, Loudspeaker())
        with pytest.raises(voice.VoiceFailed):
            await says.speech(f"The {SECRET}.", "en").begun()
        await synthesis.close()
    assert SECRET not in log.getvalue()
