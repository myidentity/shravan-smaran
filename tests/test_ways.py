"""How a club reads, said in one word by one function: whoever asked `clubs.kind` asks it."""

from types import SimpleNamespace

import pytest

from server.ways import WAYS, way_of


@pytest.mark.parametrize(("kind", "writes", "way"), [("together", 0, "together"), ("apart", 0, "apart"), ("apart", 1, "letters"), ("evening", 0, "evening")])
def test_it_is_one_of_four_words(kind, writes, way):
    assert way_of(SimpleNamespace(kind=kind, writes=writes)) == way and way in WAYS


def test_only_who_reads_apart_can_write_to_each_other():
    with pytest.raises(ValueError):
        way_of(SimpleNamespace(kind="together", writes=1))
