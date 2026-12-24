import pytest

from book.sarvam import PATIENT, Plain, ask
from tests.stand_in import refused


def asked(answers, **more):
    answers, sleeps = list(answers), []

    def call():
        answer = answers.pop(0)
        if isinstance(answer, Exception):
            raise answer
        return answer

    return ask(call, sleeps.append, **more), sleeps


def test_a_long_run_waits_2_then_5_then_10_seconds_and_goes_on():
    assert asked([refused(429)] * 3 + ["made"], waits=PATIENT) == ("made", [2, 5, 10])


def test_a_long_run_does_not_wait_for_ever():
    with pytest.raises(Plain, match="429"):
        asked([refused(429)] * 4, waits=PATIENT)


def test_only_a_429_is_waited_for():
    with pytest.raises(Plain, match="403"):
        asked([refused(403), "made"], waits=PATIENT)


def test_what_sarvam_refused_or_never_got_is_not_billed_and_the_rest_may_be():
    import httpx

    from book.sarvam import NotBilled

    for unbilled in (refused(403), refused(422), httpx.ConnectError("no network")):
        with pytest.raises(NotBilled):
            asked([unbilled])
    for perhaps in (refused(500), httpx.ReadTimeout("no answer")):
        with pytest.raises(Plain) as said:
            asked([perhaps])
        assert not isinstance(said.value, NotBilled)
