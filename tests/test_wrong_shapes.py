"""Sarvam's real kit on a pretend network: a 200 whose body is not what the kit expects ends in one plain sentence."""

import httpx
import pytest
from sarvamai import SarvamAI

from book import say, translate

SENTENCE = "Shravan Smaran. Listen, remember."
CHAT = '{"id":"a","created":1,"model":"sarvam-105b","object":"chat.completion","choices":[]}'
BODIES = ['{"hello": 1}', "[]", "null", "not json", "", '{"audios": null}', '{"audios": []}', '{"audios": ["abc"]}', CHAT]


def client_that_gets(body):
    def make_client(env):
        answer = httpx.MockTransport(lambda request: httpx.Response(200, content=body.encode()))
        return SarvamAI(api_subscription_key="stand-in", httpx_client=httpx.Client(transport=answer))

    return make_client


@pytest.mark.parametrize("body", BODIES)
@pytest.mark.parametrize("command", [say, translate])
def test_an_answer_of_the_wrong_shape_is_one_plain_sentence(command, body, tmp_path, capsys):
    out = ["--out", str(tmp_path / "one.wav")] if command is say else []
    code = command.main(["--lang", "en", *out, SENTENCE, "--yes"], env={}, make_client=client_that_gets(body))
    shown = capsys.readouterr()
    assert code != 0
    assert shown.out == ""
    assert "refused the request" not in shown.err
    assert shown.err.strip().splitlines()[-1].startswith(("Sarvam's answer", "What Sarvam returned", "Sarvam returned"))
    assert not (tmp_path / "one.wav").exists()
