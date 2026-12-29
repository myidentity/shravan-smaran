"""The counting of `python -m tests.shelf --clubs`, on answers that are made up, and that it sends nothing without `--yes`."""

import pytest

from tests import shelf
from tests.club_requests import MADE_UP, REQUESTS
from tests.clubs_stand_ins import AtTheClubs
from tests.shelf import Watched, _side_by_side
from tests.shelf_of_clubs import bars, is_right, measure_clubs, rows_that_stand_there, what_it_costs
from tests.shelf_stand_ins import FIVE, Wire, beside
from tests.worker_stand_ins import purse_in
from worker.suits import Kit


def asked(place, clubs, suits, first=None, ms=1000, language="en"):
    return {"language": language, "request": "", "place": place, "suits": suits, "first": first, "clubs": clubs, "ms": ms}


@pytest.mark.parametrize(
    ("clubs", "suits", "first", "right"),
    [(["Slow"], ["Slow"], "Slow", True), (["Own", "Slow"], ["Own", "Slow"], "Slow", True), (["Own"], ["Own", "Slow"], "Slow", False), (["Bus"], ["Bus"], None, True), (["Slow"], ["Bus"], None, False),
     ([], ["Bus"], None, False), ([], [], None, True), (["Bus"], [], None, False)],
)  # fmt: skip
def test_what_is_right(clubs, suits, first, right):
    assert is_right(asked(0, clubs, suits, first)) is right


def a_whole_run(six=6, first=3, nothing=2, ms=3000, language="en"):
    """Ten made-up askings, of which so many are right."""
    rows = [asked(k, (["Slow"] if k < first else ["Own", "Slow"]) if k < six else [], ["Slow"], "Slow" if k < 3 else None, ms, language) for k in range(6)]
    rows += [asked(6 + k, ["Slow"], ["Slow", "Own"], None, ms, language) for k in range(2)]
    return rows + [asked(8 + k, [] if k < nothing else ["Slow"], [], None, ms, language) for k in range(2)]


@pytest.mark.parametrize(
    ("language", "came", "below"),
    [("en", {}, None), ("en", {"six": 5}, None), ("en", {"six": 4}, 0), ("kn", {"six": 4}, None), ("kn", {"six": 3}, 0), ("en", {"first": 2}, 1), ("kn", {"nothing": 1}, 2), ("en", {"ms": 3001}, 3)],
)
def test_the_bars_are_five_and_four_of_six_all_three_examples_none_of_two_and_three_seconds(language, came, below):
    assert [enough for _, _, enough in bars(a_whole_run(**came, language=language), language)] == [k != below for k in range(4)]


def test_ten_clubs_stand_there_and_a_request_names_only_those():
    names = {row["name"] for row in rows_that_stand_there().values()}
    assert len(names) == 10 and len(MADE_UP) == 6 and [len(REQUESTS[code]) for code in ("en", "kn")] == [10, 10]
    assert all(suits <= names and (first is None or first in suits) for code in REQUESTS for _, suits, first in REQUESTS[code])


async def test_all_twenty_are_asked_as_the_app_asks_and_all_that_came_is_kept(tmp_path, capsys):
    sarvam, wire, kept = AtTheClubs("Slow readers", "Sunday readers", whys={"Slow readers": "They write without hurry.", "Sunday readers": "Four readers hear it."}), Wire({"query: ": beside(*FIVE)}), []
    kit = Kit(sarvam, wire.way(), purse_in(tmp_path))
    kit.way.of = _all_near(kit.way.of)
    await measure_clubs(kit, ("en", "kn"), _side_by_side, Watched, kept.extend)
    assert len(kept) == 20 and [len(texts) for texts in wire.asked] == [10] + [1] * 20, "the vectors of all ten in one request"
    assert all(row["clubs"][0] == row["first"] for row in kept if row["first"]) and sum(bool(row["first"]) for row in kept) == 6, "an example brings its own club, as in the app"
    english = [row for row in kept if row["language"] == "en" and row["first"] in (None, "Slow readers")]
    assert all(row["clubs"] == ["Slow readers", "Sunday readers"] and row["sentences"] == ["They write without hurry.", "We hear it every Sunday evening, and then we talk."] for row in english)
    assert all(row["thrown_out"] == {"Sunday readers": "Four readers hear it."} and row["rupees"] > 0 for row in english)
    said = capsys.readouterr().err
    assert "BELOW  en: where nothing suits no club comes, 2 of 2: 0" in said and "Slow readers: They write without hurry." in said and "NOT NAMED" in said


async def test_hindi_is_asked_by_itself_and_counted_without_bars_with_the_club_of_every_language_in_it(tmp_path, capsys):
    assert rows_that_stand_there(["hi"])["club_10"]["languages"] == ["en", "kn", "hi"] and rows_that_stand_there()["club_10"]["languages"] == ["en", "kn"]
    kept = []
    await measure_clubs(Kit(AtTheClubs("Slow readers"), Wire({"query: ": beside(*FIVE)}).way(), purse_in(tmp_path)), ("hi",), _side_by_side, Watched, kept.extend)
    assert len(kept) == 10 and all(row["language"] == "hi" for row in kept)
    said = capsys.readouterr().err
    assert f"hi: {sum(map(is_right, kept))} of 10 are right" in said and 3 <= sum(map(is_right, kept)) < 10 and "BELOW" not in said


def _all_near(of):
    """Slow readers and Sunday readers lie near every request."""

    async def near(texts):
        vectors, tokens = await of(texts)
        if len(texts) == 10:
            vectors[0], vectors[6] = beside(FIVE[0]), beside(FIVE[1])
        return vectors, tokens

    return near


def test_without_yes_nothing_is_sent_and_it_says_what_it_would_cost(monkeypatch, capsys):
    monkeypatch.setattr(shelf, "the_kit", None)
    assert shelf.main(["--limit", "1", "--clubs"]) == 0
    said, (about, most) = capsys.readouterr().err, what_it_costs(("en", "kn"))
    assert f"About Rs {about:.2f}, at the very most Rs {most:.2f}. Nothing was sent" in said and 0.1 < about < 0.6 and about < most < 4


@pytest.mark.parametrize("wrong", [[], ["--clubs", "--only", "near"], ["--clubs", "one.webm"]])
def test_it_is_one_measure_or_another(wrong):
    with pytest.raises(SystemExit):
        shelf.main(["--limit", "1", *wrong])
