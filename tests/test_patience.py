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
