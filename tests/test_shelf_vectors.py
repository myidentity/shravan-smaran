"""The books of the shelf as numbers (`book/vectors.py`): what is sent, what it costs, what is kept, and that nothing old is used. Over a made-up wire."""

import dataclasses
import json
import math

import httpx
import pytest

from book import vectors
from book.ledger import Ledger
from book.prices import vectors_cost
from book.sarvam import NotBilled, Plain, ask
from book.shelf import load_shelf
from book.vectors import load_vectors, nearest, words_of
from tests.shelf_stand_ins import KEY, Wire, direction


@pytest.fixture
def run(tmp_path):
    """The command, in a folder of its own."""

    def run(*argv, wire=None, env={"SARVAM_API_KEY": KEY}):
        run.wire = wire or Wire()
        return vectors.main(list(argv), env=env, data=tmp_path, path=run.path, transport=run.wire.transport, sleep=lambda _: None)

    run.path, run.ledger = tmp_path / "vectors.json", tmp_path / "ledger.jsonl"
    return run


def test_the_kept_vectors_are_of_todays_rows():
    """Red until `python -m book.vectors --yes` has been run on the shelf as it is now."""
    kept = load_vectors(load_shelf())
    assert list(kept) == [book.id for book in load_shelf().books]
    assert all(len(vector) == 768 and math.isclose(sum(number**2 for number in vector), 1, abs_tol=0.001) for vector in kept.values())


def test_without_yes_it_says_what_it_costs_and_sends_nothing(run, capsys):
    assert run() == 0
    said = capsys.readouterr().err
    assert f"{len(load_shelf().books)} books" in said and "at most Rs 0.0" in said and "Nothing was sent" in said
    assert run.wire.asked == [] and not run.path.exists() and not run.ledger.exists()


def test_each_book_goes_once_in_english_with_all_that_it_may_be_found_by(run):
    assert run("--yes", "--limit", "1") == 0
    (texts,) = run.wire.asked
    books = load_shelf().books
    assert len(texts) == len(books)
    for text, book in zip(texts, books):
        assert text.startswith("title: none | text: ") and text.isprintable()
        for part in (book.name["en"], *book.also, book.writer["en"], book.tongue["en"], book.says["en"], book.moods):
            assert part in text, (book.id, part)
    assert "Shyam’s Mother" in texts[0], "the first book's name comes from the page's own words"


def test_what_is_kept_is_the_vector_of_its_own_book(run):
    hungry = next(book for book in load_shelf().books if book.id == "hungry_stones")
    assert run("--yes", "--limit", "1", wire=Wire({hungry.name["en"]: direction(700)})) == 0
    assert load_vectors(load_shelf(), run.path)["hungry_stones"] == direction(700), "the answer's rows say their places, and need not come in order"


def test_a_vector_of_an_older_row_is_not_used(run):
    run("--yes", "--limit", "1")
    shelf = load_shelf()
    changed = dataclasses.replace(shelf.books[3], moods=shelf.books[3].moods + ", rain")
    with pytest.raises(Plain, match=f"{shelf.books[3].id}.*book.vectors"):
        load_vectors(dataclasses.replace(shelf, books=(*shelf.books[:3], changed, *shelf.books[4:])), run.path)
    with pytest.raises(Plain, match="book.vectors"):
        load_vectors(shelf, run.path.with_name("none.json"))


def test_it_is_held_in_the_ledger_and_then_costs_what_it_was(run):
    assert run("--yes", "--limit", "1") == 0
    rows = [json.loads(row) for row in run.ledger.read_text().splitlines()]
    tokens = sum(len(text) // 4 for text in run.wire.asked[0])
    assert [row["product"] for row in rows] == ["embeddinggemma-2"] * 2 and rows[1]["rupees"] == pytest.approx(tokens * 2 / 1_000_000)
    assert rows[1]["rupees"] < rows[0]["rupees"] < 0.05
    assert vectors_cost(1_000_000) == 2.0, "Rs 2 a million tokens"


def test_past_the_limit_or_without_a_key_nothing_is_sent(run, capsys):
    assert run("--yes", "--limit", "0.0001") == 1 and run.wire.asked == []
    assert run("--yes", env={}) == 1 and run.wire.asked == []
    assert "SARVAM_API_KEY" in capsys.readouterr().err


@pytest.mark.parametrize(("status", "rupees"), [(400, 0), (403, 0), (500, None)])
def test_a_refusal_ends_it_plainly_and_costs_nothing_unless_sarvam_may_have_done_it(run, capsys, status, rupees):
    assert run("--yes", "--limit", "1", wire=Wire(goes_wrong=[status])) == 1
    assert "Traceback" not in capsys.readouterr().err and not run.path.exists()
    assert (Ledger(run.ledger).spent() == 0) is (rupees == 0)


def test_too_many_at_once_is_waited_for_and_asked_again(run):
    assert run("--yes", "--limit", "1", wire=Wire(goes_wrong=[429])) == 0
    assert len(run.wire.asked) == 2 and run.path.exists()


@pytest.mark.parametrize(
    "body",
    [
        "no json",
        {"data": []},
        {"data": [{"index": 0, "embedding": [0.1] * 767}], "usage": {"prompt_tokens": 3}},
        {"data": [{"index": 1, "embedding": [0.1] * 768}], "usage": {"prompt_tokens": 3}},
        {"data": [{"index": 0, "embedding": ["a"] * 768}], "usage": {"prompt_tokens": 3}},
        {"data": [{"index": 0, "embedding": [0.1] * 768}]},
        [],
    ],
)
async def test_an_answer_of_another_shape_is_not_used(body):
    answer = httpx.Response(200, text=body) if isinstance(body, str) else httpx.Response(200, json=body)
    with pytest.raises(Plain, match="shape"):
        await vectors.Vectors(KEY, httpx.MockTransport(lambda _: answer)).of(["title: none | text: a"])


def test_a_line_that_is_not_there_is_told_as_the_others_are():
    with pytest.raises(NotBilled, match="ConnectError"):
        ask(lambda: _raise(httpx.ConnectError("no words of mine")))


def _raise(problem):
    raise problem


def test_the_nearest_come_first_and_only_so_many():
    there = {"far": direction(1), "near": direction(0), "between": direction(0, 1, 0.8), "less": direction(0, 1, 0.9)}
    assert nearest(direction(0), there) == ["near", "between", "less", "far"]
    assert nearest(direction(0), there, 2) == ["near", "between"]
