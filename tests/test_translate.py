from book import translate
from book.sarvam import client_from_environment
from tests.stand_in import StandIn, never_called, refused, written

SENTENCE = "Shravan Smaran. Listen, remember."
KANNADA = "ಶ್ರವಣ ಸ್ಮರಣ. ಕೇಳಿ, ನೆನಪಿಡಿ."
MARATHI = "श्रवण स्मरण. ऐका, लक्षात ठेवा."
KEY = {"SARVAM_API_KEY": "stand-in-secret-0000"}


def run(argv, client=None, env=KEY, sleeps=None):
    make_client = never_called if client is None else (lambda env: client)
    record = (lambda seconds: sleeps.append(seconds)) if sleeps is not None else (lambda seconds: None)
    return translate.main(argv, env=env, make_client=make_client, sleep=record)


def test_without_yes_nothing_is_sent(capsys):
    code = run(["--lang", "kn", SENTENCE])
    shown = capsys.readouterr()
    assert code == 0
    assert shown.out == ""
    assert SENTENCE in shown.err
    assert "Nothing was sent" in shown.err
    assert "at most Rs" in shown.err


def test_with_no_key_one_plain_sentence_and_a_non_zero_exit(capsys):
    code = translate.main(["--lang", "kn", SENTENCE, "--yes"], env={}, make_client=client_from_environment)
    shown = capsys.readouterr()
    assert code != 0
    assert shown.out == ""
    assert "SARVAM_API_KEY" in shown.err
    assert "Traceback" not in shown.err


def test_the_key_is_never_in_the_output(capsys):
    run(["--lang", "kn", SENTENCE])
    run(["--lang", "kn", SENTENCE, "--yes"], client=StandIn([written(KANNADA)]))
    run(["--lang", "kn", SENTENCE, "--yes"], client=StandIn([refused(403)]))
    shown = capsys.readouterr()
    assert KEY["SARVAM_API_KEY"] not in shown.out + shown.err


def test_the_request_carries_the_model_without_thinking(capsys):
    client = StandIn([written(KANNADA)])
    run(["--lang", "kn", SENTENCE, "--yes"], client=client)
    (request,) = client.calls
    assert request["model"] == "sarvam-105b"
    assert "reasoning_effort" in request and request["reasoning_effort"] is None
    assert request["request_options"] == {"max_retries": 0}
    said = " ".join(message["content"] for message in request["messages"])
    assert SENTENCE in said
    assert "Kannada" in said
    assert "script" in said


def test_the_sentence_alone_comes_out(capsys):
    code = run(["--lang", "kn", SENTENCE, "--yes"], client=StandIn([written("  " + KANNADA + "\n")]))
    shown = capsys.readouterr()
    assert code == 0
    assert shown.out == KANNADA + "\n"


def test_the_cost_printed_is_the_cost_of_the_tokens_the_answer_reports(capsys):
    client = StandIn([written(KANNADA, tokens_in=1000, tokens_out=400)])
    run(["--lang", "kn", SENTENCE, "--yes"], client=client)
    shown = capsys.readouterr()
    assert "1000 tokens in" in shown.err
    assert "400 tokens out" in shown.err
    assert "Rs 0.0200" in shown.err


def test_an_answer_in_the_wrong_script_is_refused(capsys):
    code = run(["--lang", "kn", SENTENCE, "--yes"], client=StandIn([written(MARATHI)]))
    shown = capsys.readouterr()
    assert code != 0
    assert shown.out == ""
    assert "DEVANAGARI" in shown.err


def test_one_foreign_letter_in_a_right_answer_is_refused(capsys):
    code = run(["--lang", "kn", SENTENCE, "--yes"], client=StandIn([written(KANNADA + " ऐका")]))
    assert code != 0
    assert capsys.readouterr().out == ""


def test_an_answer_with_no_letter_of_the_language_is_refused(capsys):
    code = run(["--lang", "kn", SENTENCE, "--yes"], client=StandIn([written(SENTENCE)]))
    shown = capsys.readouterr()
    assert code != 0
    assert shown.out == ""
    assert "Kannada" in shown.err


def test_english_refuses_a_letter_of_an_indian_script(capsys):
    code = run(["--lang", "en", KANNADA, "--yes"], client=StandIn([written("Listen, ನೆನಪಿಡಿ.")]))
    assert code != 0
    assert capsys.readouterr().out == ""


def test_an_empty_answer_is_refused(capsys):
    for nothing in ["", "   \n", None]:
        code = run(["--lang", "kn", SENTENCE, "--yes"], client=StandIn([written(nothing)]))
        shown = capsys.readouterr()
        assert code != 0
        assert shown.out == ""
        assert "empty" in shown.err


def test_the_cost_is_printed_even_when_the_answer_is_refused(capsys):
    run(["--lang", "kn", SENTENCE, "--yes"], client=StandIn([written(MARATHI, tokens_in=1000, tokens_out=400)]))
    assert "Rs 0.0200" in capsys.readouterr().err


def test_a_429_is_asked_once_more_after_0_6_seconds_then_reported(capsys):
    sleeps = []
    client = StandIn([refused(429), written(KANNADA)])
    assert run(["--lang", "kn", SENTENCE, "--yes"], client=client, sleeps=sleeps) == 0
    assert sleeps == [0.6] and len(client.calls) == 2
    capsys.readouterr()

    sleeps = []
    client = StandIn([refused(429), refused(429), written(KANNADA)])
    code = run(["--lang", "kn", SENTENCE, "--yes"], client=client, sleeps=sleeps)
    shown = capsys.readouterr()
    assert code != 0
    assert sleeps == [0.6] and len(client.calls) == 2
    assert shown.out == ""
    assert "429" in shown.err
    assert "Traceback" not in shown.err


def test_an_answer_cut_off_at_the_token_limit_is_refused(capsys):
    code = run(["--lang", "kn", SENTENCE, "--yes"], client=StandIn([written(KANNADA, finish="length")]))
    shown = capsys.readouterr()
    assert code != 0
    assert shown.out == ""
    assert "cut off" in shown.err


def test_an_empty_sentence_is_refused_before_it_is_sent(capsys):
    assert run(["--lang", "kn", "  ", "--yes"]) != 0
    assert "empty" in capsys.readouterr().err
