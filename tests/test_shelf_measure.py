"""The counting of `tests/shelf.py`, on answers that are made up, and that it sends nothing without `--yes`."""

import pytest

from book.shelf import load_shelf
from book.vectors import A_REQUEST
from tests import shelf
from tests.shelf import AS_IT_IS, IN_ENGLISH, measure_near, near_costs, near_counts
from tests.shelf_requests import REQUESTS
from tests.shelf_stand_ins import Wire, direction
from tests.stand_in import written
from tests.worker_stand_ins import Sarvam, purse_in

HERE = {book.id: direction(k) for k, book in enumerate(load_shelf().books)}


class MadeKit:
    def __init__(self, folder, wire, writings=()):
        self.client, self.way, self.purse = Sarvam(writings=writings), wire.way(), purse_in(folder)


def near(language, way, place):
    return {"language": language, "way": way, "place": place}


def test_the_fifth_is_near_and_the_sixth_is_not():
    rows = [near("en", AS_IT_IS, 1), near("en", AS_IT_IS, 5), near("en", AS_IT_IS, 6), near("kn", AS_IT_IS, 20), near("kn", IN_ENGLISH, 2)]
    assert near_counts(rows) == {("en", AS_IT_IS): (2, 3), ("kn", AS_IT_IS): (0, 1), ("kn", IN_ENGLISH): (1, 1)}


async def test_the_ten_requests_go_as_they_are_and_the_kannada_ones_in_english_too(tmp_path, monkeypatch):
    monkeypatch.setattr(shelf, "load_vectors", lambda _: HERE)
    ten = [row for row in REQUESTS if row[0] == "one"]
    right = {A_REQUEST + text: HERE[ids[0]] for _, ids, english, kannada in ten for text in (english, kannada)}
    wire, kept = Wire(right), []
    kit = MadeKit(tmp_path, wire, [written(ids and english) for _, ids, english, _ in ten])
    await measure_near(kit, ("en", "kn"), kept.extend)
    assert near_counts(kept) == {("en", AS_IT_IS): (10, 10), ("kn", AS_IT_IS): (10, 10), ("kn", IN_ENGLISH): (10, 10)}
    assert len(wire.asked) == 30 and len(kit.client.asked_to_write) == 10
    assert {row["in_english"] for row in kept if row["way"] == IN_ENGLISH} == {row[2] for row in ten}
    assert all(len(row["nearest"]) == 5 for row in kept)


async def test_one_that_fails_does_not_lose_the_others(tmp_path, monkeypatch, capsys):
    monkeypatch.setattr(shelf, "load_vectors", lambda _: HERE)
    kept = []
    await measure_near(MadeKit(tmp_path, Wire(goes_wrong=[500])), ("en",), kept.extend)
    assert len(kept) == 9 and "1 of 10 did not come" in capsys.readouterr().err


@pytest.mark.parametrize("languages", [("en",), ("kn",), ("en", "kn")])
def test_near_costs_paise(languages):
    assert 0 < near_costs(languages) < 0.05


def test_without_yes_nothing_is_sent(monkeypatch, capsys):
    monkeypatch.setattr(shelf, "Kit", None)
    assert shelf.main(["--limit", "1", "--only", "near"]) == 0 and "Nothing was sent" in capsys.readouterr().err
