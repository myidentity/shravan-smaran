import httpx
import pytest

from book import say
from book.sarvam import client_from_environment
from tests.stand_in import StandIn, never_called, refused, spoken, wav_bytes

SENTENCE = "Shravan Smaran. Listen, remember."
KEY = {"SARVAM_API_KEY": "stand-in-secret-0000"}


def run(argv, client=None, env=KEY, sleeps=None):
    make_client = never_called if client is None else (lambda env: client)
    record = (lambda seconds: sleeps.append(seconds)) if sleeps is not None else (lambda seconds: None)
    return say.main(argv, env=env, make_client=make_client, sleep=record)


def test_without_yes_nothing_is_sent(tmp_path, capsys):
    out = tmp_path / "one.wav"
    code = run(["--lang", "en", "--out", str(out), SENTENCE])
    shown = capsys.readouterr()
    assert code == 0
    assert not out.exists()
    assert SENTENCE in shown.out + shown.err
    assert "Nothing was sent" in shown.out + shown.err


def test_with_no_key_one_plain_sentence_and_a_non_zero_exit(tmp_path, capsys):
    out = tmp_path / "one.wav"
    code = say.main(["--lang", "en", "--out", str(out), SENTENCE, "--yes"], env={}, make_client=client_from_environment)
    shown = capsys.readouterr()
    assert code != 0
    assert "SARVAM_API_KEY" in shown.err
    assert "Traceback" not in shown.out + shown.err
    assert not out.exists()


def test_the_key_is_never_in_the_output(tmp_path, capsys):
    run(["--lang", "en", "--out", str(tmp_path / "a.wav"), SENTENCE])
    run(["--lang", "en", "--out", str(tmp_path / "b.wav"), SENTENCE, "--yes"], client=StandIn([spoken()]))
    run(["--lang", "en", "--out", str(tmp_path / "c.wav"), SENTENCE, "--yes"], client=StandIn([refused(403)]))
    shown = capsys.readouterr()
    assert KEY["SARVAM_API_KEY"] not in shown.out + shown.err


def test_the_request_carries_the_model_the_voice_and_the_language(tmp_path):
    client = StandIn([spoken()])
    run(["--lang", "kn", "--out", str(tmp_path / "one.wav"), "ಕೇಳಿ, ನೆನಪಿಡಿ.", "--yes"], client=client)
    (request,) = client.calls
    assert request["model"] == "bulbul:v4-flash"
    assert request["speaker"] == "aparna_en_companion"
    assert request["language_code"] == "kn-IN"
    assert request["text"] == "ಕೇಳಿ, ನೆನಪಿಡಿ."
    assert request["speech_sample_rate"] == 24000
    assert request["output_audio_codec"] == "wav"


def test_the_cost_printed_is_the_cost_of_the_characters_sent(tmp_path, capsys):
    text = "a" * 500
    client = StandIn([spoken()])
    run(["--lang", "en", "--out", str(tmp_path / "one.wav"), text, "--yes"], client=client)
    shown = capsys.readouterr()
    assert len(client.calls[0]["text"]) == 500
    assert "500 characters" in shown.err
    assert "Rs 1.0000" in shown.err


def test_the_cost_is_shown_before_anything_is_sent(tmp_path, capsys):
    run(["--lang", "en", "--out", str(tmp_path / "one.wav"), SENTENCE])
    shown = capsys.readouterr()
    assert "33 characters" in shown.err
    assert "Rs 0.0660" in shown.err


def test_the_sound_sarvam_returns_is_written_to_the_path_given(tmp_path, capsys):
    sound = wav_bytes(seconds=1.5)
    out = tmp_path / "deep" / "one.wav"
    code = run(["--lang", "en", "--out", str(out), SENTENCE, "--yes"], client=StandIn([spoken(sound)]))
    shown = capsys.readouterr()
    assert code == 0
    assert out.read_bytes() == sound
    assert "1.50 s" in shown.err
    assert "24000 Hz" in shown.err


def test_a_429_is_asked_once_more_after_0_6_seconds(tmp_path):
    client = StandIn([refused(429), spoken()])
    sleeps = []
    out = tmp_path / "one.wav"
    code = run(["--lang", "en", "--out", str(out), SENTENCE, "--yes"], client=client, sleeps=sleeps)
    assert code == 0
    assert sleeps == [0.6]
    assert len(client.calls) == 2
    assert out.exists()


def test_a_second_429_is_reported_in_a_plain_sentence(tmp_path, capsys):
    client = StandIn([refused(429), refused(429), spoken()])
    sleeps = []
    out = tmp_path / "one.wav"
    code = run(["--lang", "en", "--out", str(out), SENTENCE, "--yes"], client=client, sleeps=sleeps)
    shown = capsys.readouterr()
    assert code != 0
    assert len(client.calls) == 2
    assert sleeps == [0.6]
    assert "429" in shown.err
    assert "Traceback" not in shown.out + shown.err
    assert not out.exists()


def test_the_kits_own_retries_are_switched_off(tmp_path):
    client = StandIn([spoken()])
    run(["--lang", "en", "--out", str(tmp_path / "one.wav"), SENTENCE, "--yes"], client=client)
    assert client.calls[0]["request_options"] == {"max_retries": 0}


def test_another_refusal_is_not_asked_again(tmp_path, capsys):
    client = StandIn([refused(403), spoken()])
    code = run(["--lang", "en", "--out", str(tmp_path / "one.wav"), SENTENCE, "--yes"], client=client)
    shown = capsys.readouterr()
    assert code != 0
    assert len(client.calls) == 1
    assert "403" in shown.err
    assert "Traceback" not in shown.out + shown.err


def test_a_text_too_long_for_one_request_is_refused_before_it_is_sent(tmp_path, capsys):
    code = run(["--lang", "en", "--out", str(tmp_path / "one.wav"), "a" * 2501, "--yes"])
    assert code != 0
    assert "2,500" in capsys.readouterr().err


def test_a_language_outside_the_eight_is_refused(tmp_path):
    with pytest.raises(SystemExit):
        run(["--lang", "ml", "--out", str(tmp_path / "one.wav"), SENTENCE])


def test_no_network_is_said_in_a_plain_sentence(tmp_path, capsys):
    client = StandIn([httpx.ConnectError("name not known")])
    code = run(["--lang", "en", "--out", str(tmp_path / "one.wav"), SENTENCE, "--yes"], client=client)
    shown = capsys.readouterr()
    assert code != 0
    assert "could not be reached" in shown.err
    assert "Traceback" not in shown.out + shown.err


def test_a_place_that_cannot_be_written_is_said_before_anything_is_sent(tmp_path, capsys):
    (tmp_path / "a-file").write_text("x")
    locked = tmp_path / "locked"
    locked.mkdir(mode=0o500)
    for out in [tmp_path, tmp_path / "a-file" / "one.wav", locked / "one.wav", locked / "deep" / "one.wav"]:
        code = run(["--lang", "en", "--out", str(out), SENTENCE, "--yes"])  # a client here would be an error
        shown = capsys.readouterr()
        assert code != 0, out
        assert "cannot be written" in shown.err
        assert "Traceback" not in shown.err
