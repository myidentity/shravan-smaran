"""The requests for the check and the answer as Sarvam's own kit puts them on the wire, and its answers as the kit reads
them. The wire is made up: nothing leaves this machine."""

import json

import httpx
import pytest
from sarvamai import AsyncSarvamAI

from tests.worker_stand_ins import ANNA, club_in, notebook_of, press, purse_in
from worker.judge import Judge

CHECK = {
    "model": "sarvam-prism",
    "answers": {
        "later": {"type": "noul", "noul": 0.1},
        "told": {"type": "noul", "noul": 0.5},
        "itself": {"type": "noul", "noul": 0.1},
        "about": {
            "type": "choice", "choice": "story", "confidence": 0.9,
            "probabilities": {"story": 0.94, "world": 0.03, "view": 0.02, "friends": 0.01},
        },
    },
    "usage": {"input_tokens": 5000, "output_tokens": 0},
}
PROVED = {"tells": 0.8, "adds": 0.2, "gives": 0.9}
PROOF = CHECK | {"answers": {name: {"type": "noul", "noul": value} for name, value in PROVED.items()}}
WRITTEN = {
    "id": "made-up", "object": "chat.completion", "created": 0, "model": "sarvam-105b-conversations",
    "choices": [
        {"index": 0, "finish_reason": "stop", "message": {"role": "assistant", "content": "He hid it under the mat."}}
    ],
    "usage": {"prompt_tokens": 5000, "completion_tokens": 9, "total_tokens": 5009},
}


@pytest.fixture
def wire():
    """Sarvam's kit with a made-up wire; `sent` is what went over it."""
    sent, checks = [], [CHECK, PROOF]

    def answer(request):
        body = json.loads(request.content)
        sent.append((request.url.path, body))
        return httpx.Response(200, json=checks.pop(0) if "questions" in body else WRITTEN)

    client = AsyncSarvamAI(
        api_subscription_key="a-made-up-key", httpx_client=httpx.AsyncClient(transport=httpx.MockTransport(answer))
    )
    return client, sent


async def test_one_question_over_the_wire(wire, tmp_path, made_night):
    client, sent = wire
    db = club_in(tmp_path)
    notebook = notebook_of(db, ANNA)
    judge = Judge(client, purse_in(tmp_path), made_night, notebook)
    answer = await judge.answer(notebook.ask(press(db, ANNA)), "Where is the key?")
    assert (answer.kind, answer.text) == ("answer", "He hid it under the mat.")

    chats = [body for path, body in sent if "messages" in body]
    checks = [body for path, body in sent if "questions" in body]
    assert len(chats) == 1 and len(checks) == 2
    assert "reasoning_effort" in chats[0] and chats[0]["reasoning_effort"] is None  # sent as null: no thinking
    assert chats[0]["model"] == "sarvam-105b-conversations" and chats[0]["temperature"] == 0.2
    assert checks[0]["questions"]["later"]["criteria"].keys() == {"true", "false"}
    assert checks[0]["questions"]["about"]["criteria"].keys() == {"story", "world", "view", "friends"}
    assert checks[0]["state"] == checks[1]["state"]
    assert purse_in(tmp_path).spent() == pytest.approx((2 * 5000 * 4 + 5000 * 10 + 9 * 25) / 1e6)
