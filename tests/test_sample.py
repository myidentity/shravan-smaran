from book.sample import SAMPLE
from book.sound import RATE, decode


def test_a_fresh_copy_can_be_heard():
    assert SAMPLE.stat().st_size < 1_000_000
    assert 10 < len(decode(SAMPLE)) / RATE < 90
