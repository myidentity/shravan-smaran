"""The counting of `tests/shelf.py`, on answers that are made up, and that it sends nothing without `--yes`."""

from types import SimpleNamespace

import pytest

from book.sarvam import Plain
from book.vectors import A_REQUEST
from tests import shelf
from tests.shelf import AS_IT_IS, IN_ENGLISH, bars, is_right, measure_heard, measure_near, measure_one, measure_whole, near_costs, near_counts
from tests.shelf_requests import REQUESTS
from tests.shelf_stand_ins import HERE, AtTheShelf, Wire, beside, chose, held
from tests.stand_in import refused, written
from tests.worker_stand_ins import Sarvam, purse_in
from worker.suits import Kit


@pytest.fixture(autouse=True)
def made_up_vectors(monkeypatch):
    monkeypatch.setattr(shelf, "load_vectors", lambda _: HERE)


def kit_in(folder, wire, writings=(), checks=()):
    return Kit(Sarvam(checks=checks, writings=writings), wire.way(), purse_in(folder))


# Near


def near(language, way, place):
    return {"language": language, "way": way, "place": place}


def test_the_fifth_is_near_and_the_sixth_is_not():
    rows = [near("en", AS_IT_IS, 1), near("en", AS_IT_IS, 5), near("en", AS_IT_IS, 6), near("kn", AS_IT_IS, 20), near("kn", IN_ENGLISH, 2)]
    assert near_counts(rows) == {("en", AS_IT_IS): (2, 3), ("kn", AS_IT_IS): (0, 1), ("kn", IN_ENGLISH): (1, 1)}


async def test_the_eleven_requests_for_one_book_go_as_they_are_and_the_kannada_ones_in_english_too(tmp_path):
    of_one = [row for row in REQUESTS if row[0] == "one"]
    right = {A_REQUEST + text: HERE[ids[0]] for _, ids, english, kannada in of_one for text in (english, kannada)}
    wire, kept = Wire(right), []
    kit = kit_in(tmp_path, wire, [written(ids and english) for _, ids, english, _ in of_one])
    await measure_near(kit, ("en", "kn"), kept.extend)
    assert near_counts(kept) == {("en", AS_IT_IS): (11, 11), ("kn", AS_IT_IS): (11, 11), ("kn", IN_ENGLISH): (11, 11)}
    assert len(wire.asked) == 33 and len(kit.client.asked_to_write) == 11
    assert {row["in_english"] for row in kept if row["way"] == IN_ENGLISH} == {row[2] for row in of_one}
    assert all(len(row["nearest"]) == 5 for row in kept)


async def test_one_that_fails_does_not_lose_the_others(tmp_path, capsys):
    kept = []
    await measure_near(kit_in(tmp_path, Wire(goes_wrong=[500])), ("en",), kept.extend)
    assert len(kept) == 10 and "1 of 11 did not come" in capsys.readouterr().err


async def test_one_that_sarvam_did_not_take_is_asked_anew(tmp_path, monkeypatch):
    monkeypatch.setattr(shelf, "ONCE_MORE_AFTER", 0)
    kept = []
    await measure_near(kit_in(tmp_path, Wire(goes_wrong=[429, 429, 429])), ("en",), kept.extend)
    assert len(kept) == 11


@pytest.mark.parametrize("languages", [("en",), ("kn",), ("en", "kn")])
def test_near_costs_paise(languages):
    assert 0 < near_costs(languages) < 0.05


# The bars


def asked(kind, suits, books, ms=1000, example=False, language="en"):
    return {"language": language, "kind": kind, "suits": suits, "books": books, "ms": ms, "example": example}


@pytest.mark.parametrize(
    ("kind", "suits", "books", "right"),
    [
        ("one", ["alice"], ["godaan", "alice"], True), ("one", ["alice"], ["godaan"], False), ("one", ["alice"], [], False),
        ("some", ["alice", "godaan", "devdas"], ["alice", "x", "devdas"], True), ("some", ["alice", "godaan"], ["alice"], False),
        ("nothing", [], [], True), ("nothing", [], ["alice"], False),
    ],
)  # fmt: skip
def test_what_is_right(kind, suits, books, right):
    assert is_right(asked(kind, suits, books)) is right


def a_whole_run(one=10, first=3, some=6, nothing=4, ms=3000, language="en"):
    """Twenty made-up askings, of which so many are right."""
    rows = [asked("one", ["alice"], (["alice"] if k < first else ["godaan", "alice"]) if k < one else [], ms, k < 3, language) for k in range(10)]
    rows += [asked("some", ["alice", "godaan"], ["alice", "godaan"] if k < some else ["alice"], ms, False, language) for k in range(6)]
    return rows + [asked("nothing", [], [] if k < nothing else ["alice"], ms, False, language) for k in range(4)]


@pytest.mark.parametrize(
    ("language", "came", "below"),
    [
        ("en", {}, None), ("en", {"one": 8}, None), ("en", {"one": 7}, 0), ("kn", {"one": 7}, None), ("kn", {"one": 6}, 0), ("en", {"first": 2}, 1), ("en", {"some": 4}, None),
        ("en", {"some": 3}, 2), ("kn", {"nothing": 3}, 3), ("en", {"ms": 3001}, 4),
    ],
)  # fmt: skip
def test_the_bars_are_eight_and_seven_of_ten_all_three_examples_four_of_six_none_of_four_and_three_seconds(language, came, below):
    enough = [enough for _, _, enough in bars(a_whole_run(**came, language=language), language)]
    assert enough == [k != below for k in range(5)]


async def test_all_forty_two_are_asked_as_the_app_asks_and_all_that_came_is_kept(tmp_path, capsys):
    wire, kept = Wire({"query: ": beside("hungry_stones", "gitanjali", "alice", "godaan", "devdas")}), []
    kit = kit_in(tmp_path, wire)
    usual, chosen = kit.client._write, chose(("hungry_stones", "A palace at night."), ("alice", "Too much is said."))

    async def write(**request):
        kit.client.writings[:] = [chosen if "response_format" in request else written("In English")]
        return await usual(**request)

    kit.client.chat.completions = write
    kit.client.checks[:] = [held(hungry_stones=0.9, alice=0.1)] * 42
    await measure_whole(kit, ("en", "kn"), kept.extend)
    assert len(kept) == 42 and [row["example"] for row in kept[:21]] == [True] * 3 + [False] * 18
    assert [row["books"][0] for row in kept[:3]] == [row["suits"][0] for row in kept[:3]] and all(row["model_first"] == ["hungry_stones"] for row in kept), "an example's book is put first by code, and the measure says what the model had put there"
    english = [row for row in kept if row["language"] == "en" and row["suits"] not in (["shyamchi_aai"], ["koti_chennaya"])]
    assert len(english) == 19 and all(row["books"] == ["hungry_stones", "alice"] and row["thrown_out"] == {"alice": "Too much is said."} for row in english)
    assert all([step["product"] for step in row["steps"]] == ["embeddinggemma-2", "sarvam-105b-conversations", "sarvam-prism"] and row["rupees"] > 0 for row in english)
    said = capsys.readouterr().err
    assert "BELOW  en: where nothing suits nothing comes, 4 of 4: 0" in said and "\nen: the middle of the times" in said


async def test_the_ten_in_hindi_are_counted_and_have_no_bars(tmp_path, capsys):
    kept, kit = [], kit_in(tmp_path, Wire({"query: ": beside("hungry_stones", "gitanjali", "alice", "godaan", "devdas")}))
    usual = kit.client._write

    async def write(**request):
        kit.client.writings[:] = [chose(("hungry_stones", "पुराने महल की कहानी।")) if "response_format" in request else written("In English")]
        return await usual(**request)

    kit.client.chat.completions = write
    kit.client.checks[:] = [held(hungry_stones=0.9)] * 10
    await measure_whole(kit, ("hi",), kept.extend)
    said = capsys.readouterr().err
    assert len(kept) == 10 and "hi: 3 of 10 are right" in said and "BELOW" not in said, "the three examples, whose books code puts first"


async def test_one_asking_says_what_each_request_cost_and_takes_words_of_ones_own(tmp_path, capsys):
    kept = []
    kit = kit_in(tmp_path, Wire({"query: ": beside("alice")}), [chose(("alice", "A girl in a strange land."))], [held(alice=0.9)])
    await measure_one(kit, ("en",), "A girl and a rabbit", kept.extend)
    said = capsys.readouterr().err
    assert kept[0]["request"] == "A girl and a rabbit" and all(f"{product}: " in said for product in ("embeddinggemma-2", "sarvam-105b-conversations", "sarvam-prism"))


async def test_recordings_of_each_kind_are_heard_and_one_that_is_not_taken_is_told(tmp_path, capsys):
    files, kept = [tmp_path / f"one.{kind}" for kind in ("webm", "m4a", "ogg")], []
    for file in files:
        file.write_bytes(b"a sound")
    kit = Kit(AtTheShelf(hearings=[SimpleNamespace(transcript="Rain"), refused(400)]), None, purse_in(tmp_path))
    await measure_heard(kit, ("en",), files, kept.extend)
    assert [row["kind"] for row in kept] == ["audio/webm", "audio/mp4", "audio/ogg"] and [row["words"][:9] for row in kept] == ["Rain", "NOT TAKEN", "Quiet poe"]
    with pytest.raises(Plain, match="notes.txt"):
        await measure_heard(kit, ("en",), [tmp_path / "notes.txt"], kept.extend)


@pytest.mark.parametrize("wrong", [["--only", "heard"], ["--only", "one", "one.webm"]])
def test_recordings_are_given_to_what_hears_them_and_to_nothing_else(wrong):
    with pytest.raises(SystemExit):
        shelf.main(["--limit", "1", *wrong])


@pytest.mark.parametrize("only", ["near", "one", "whole"])
def test_without_yes_nothing_is_sent(monkeypatch, capsys, only):
    monkeypatch.setattr(shelf, "the_kit", None)
    assert shelf.main(["--limit", "1", "--only", only]) == 0 and "Nothing was sent" in capsys.readouterr().err
