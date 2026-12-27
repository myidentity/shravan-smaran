"""An open club in the store: what starting one writes, and what it does not. `MESSAGES.md`, "The shelf of clubs". The guard, which comes before it: `test_guard*`."""

import pytest

from server.moves import Refused
from tests.test_starting_store import MEERA, Made

OPEN = {"open": True, "friends": [], "kind": "letters", "hour": None}


@pytest.fixture
def made(tmp_path, made_night):
    maker = Made(tmp_path / "club.db", made_night)
    yield maker
    maker.store.close()


def test_a_club_is_open_only_when_its_starter_says_so(made):
    club, *_ = made.starts()
    assert (club.door, club.about, club.language) == ("invited", None, None)
    club, her, _ = made.starts(name="Late readers", about="Late.", **OPEN)
    assert (club.door, club.about, club.language, club.made_by) == ("open", "Late.", None, her.id)


def test_what_it_is_for_is_one_line_of_eighty_letters_or_nothing(made):
    said = {"a" * 81: "a" * 80, "  two \n lines ": "two lines", "": None, "  ": None, "\u2800": None, None: None, 7: None}
    for k, (typed, kept) in enumerate(said.items()):
        club, *_ = made.starts(name=f"Club {k}", about=typed, mark=f"mark-{k}", **OPEN)
        assert club.about == kept


def test_nobody_waits_by_name_in_an_open_club(made):
    before = made.everything()
    with pytest.raises(Refused):
        made.starts(**{**OPEN, "friends": [MEERA]})
    assert made.everything() == before


def test_a_club_by_invitation_keeps_no_sentence_that_nobody_has_looked_at(made):
    club, *_ = made.starts(about="Late.")
    assert (club.door, club.about) == ("invited", None)
