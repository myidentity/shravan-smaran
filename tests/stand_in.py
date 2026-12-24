"""A stand-in for Sarvam's client: it records what it is asked and answers from a list. No test is paid."""

import base64
import io
import wave
from types import SimpleNamespace

from sarvamai.core.api_error import ApiError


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
