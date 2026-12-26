"""What somebody says to the shelf, written down by Sarvam's saaras:v4: one recording, as the phone made it, in one request. It is held in memory and written nowhere."""

from book.languages import LANGUAGES
from book.prices import hearing_cost
from book.sarvam import NO_RETRIES_BY_THE_KIT
from worker.asking import asked
from worker.plain_letters import plain_letters
from worker.suits import LONGEST_REQUEST

MODEL = "saaras:v4"
LONGEST_SPOKEN = 12.0  # seconds; the page stops there
BIGGEST = 1_000_000  # bytes, far more than twelve seconds of any of these
KINDS = {"audio/webm": "said.webm", "audio/mp4": "said.m4a", "audio/ogg": "said.ogg", "audio/aac": "said.aac", "audio/wav": "said.wav"}  # {what a phone calls it: the name it is sent under}
MOST_KEY_TERMS = 50  # Sarvam's limit


async def written_down(transcribe, purse, sound, kind, language, shelf):
    """The words of it, empty where there are none. `transcribe`: Sarvam's `speech_to_text.transcribe`; `kind`: one of `KINDS`. How long it is only Sarvam knows, so it is paid as twelve seconds."""
    names = list(dict.fromkeys(name for book in shelf.books for name in (book.name[language], book.writer[language])))
    cost = hearing_cost(LONGEST_SPOKEN)
    with purse.take(MODEL, cost) as entry:
        answer = await asked(
            lambda: transcribe(
                file=(KINDS[kind], sound, kind),
                model=MODEL,
                mode="transcribe",
                language_code=LANGUAGES[language].sarvam_code,
                keyterms=names[:MOST_KEY_TERMS],
                request_options=NO_RETRIES_BY_THE_KIT,
            )
        )
        entry.settle(f"{LONGEST_SPOKEN:.0f} seconds at most, {language}", cost)
    return plain_letters(" ".join((answer.transcript or "").split()), names)[:LONGEST_REQUEST]
