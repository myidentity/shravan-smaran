"""The numbers of what may be used up: one option for each, and the same ones for the server and for the worker."""

import argparse
from dataclasses import astuple, fields, replace

import pytest

from book.sarvam import Plain
from server.limits import WHAT, Limits, add_limits, as_options, limits_of
from worker.aloud import WORDINGS


def parsed(options):
    parser = argparse.ArgumentParser()
    add_limits(parser)
    return limits_of(parser.parse_args(options))


def test_without_an_option_every_number_is_the_usual_one():
    assert parsed([]) == Limits()


def test_every_number_has_an_option_that_another_program_understands():
    other = replace(Limits(*("kn,mr" if isinstance(value, str) else value + 1 for value in astuple(Limits()))), put_across="kn-en")
    assert parsed(as_options(other)) == other and len(as_options(other)) == 2 * len(fields(Limits))


def test_the_languages_in_which_only_the_book_answers():
    assert Limits().only_the_book() == () and parsed(["--only-the-book-in", "kn,mr"]).only_the_book() == ("kn", "mr")


def test_the_languages_in_which_svaram_puts_nobody_right_by_itself():
    assert parsed([]).only_when_asked() == (), "in the last measure no harmless remark was corrected (README)"
    assert parsed(["--only-when-asked-in", "kn"]).only_when_asked() == ("kn",) and parsed(["--only-when-asked-in", ""]).only_when_asked() == ()


def test_the_directions_in_which_what_is_said_aloud_is_put_onto_the_others_pages():
    """Both that were measured unless somebody says otherwise; with nothing there it is switched off."""
    assert Limits().put_across == "kn-en,en-kn" and set(parsed([]).directions()) == {("kn", "en"), ("en", "kn")} == set(WORDINGS)
    assert parsed(["--put-across", "en-kn"]).directions() == (("en", "kn"),) and parsed(["--put-across="]).directions() == parsed(["--put-across", ""]).directions() == ()


@pytest.mark.parametrize("given", ["kn", "kn,en", "kn-te", "en-en", "en-kn;kn-en", "off"])
def test_what_is_no_direction_that_was_measured_is_refused_in_one_plain_sentence(given):
    with pytest.raises(Plain) as refused:
        parsed(["--put-across", given])
    assert "--put-across" in str(refused.value) and "kn-en" in str(refused.value) and "\n" not in str(refused.value)


def test_every_number_says_what_it_is():
    assert set(WHAT) == {field.name for field in fields(Limits)}


def test_the_numbers_of_letters():
    usual = Limits()
    assert (usual.letters_a_person, usual.rupees_for_letters_a_person, usual.rupees_for_letters_a_club) == (20, 1.0, 3.0)


def test_the_keepers_scans_have_twenty_rupees_a_day_of_their_own():
    assert Limits().rupees_for_scans == 20.0 and parsed(["--rupees-for-scans", "30"]).rupees_for_scans == 30.0
