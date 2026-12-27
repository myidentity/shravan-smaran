"""The numbers of what may be used up: one option for each, and the same ones for the server and for the worker."""

import argparse
from dataclasses import astuple, fields

from server.limits import WHAT, Limits, add_limits, as_options, limits_of


def parsed(options):
    parser = argparse.ArgumentParser()
    add_limits(parser)
    return limits_of(parser.parse_args(options))


def test_without_an_option_every_number_is_the_usual_one():
    assert parsed([]) == Limits()


def test_every_number_has_an_option_that_another_program_understands():
    other = Limits(*("kn,mr" if isinstance(value, str) else value + 1 for value in astuple(Limits())))
    assert parsed(as_options(other)) == other and len(as_options(other)) == 2 * len(fields(Limits))


def test_the_languages_in_which_only_the_book_answers():
    assert Limits().only_the_book() == () and parsed(["--only-the-book-in", "kn,mr"]).only_the_book() == ("kn", "mr")


def test_the_languages_in_which_svaram_puts_nobody_right_by_itself():
    assert parsed([]).only_when_asked() == (), "in the last measure no harmless remark was corrected (README)"
    assert parsed(["--only-when-asked-in", "kn"]).only_when_asked() == ("kn",) and parsed(["--only-when-asked-in", ""]).only_when_asked() == ()


def test_every_number_says_what_it_is():
    assert set(WHAT) == {field.name for field in fields(Limits)}


def test_the_numbers_of_letters():
    usual = Limits()
    assert (usual.letters_a_person, usual.rupees_for_letters_a_person, usual.rupees_for_letters_a_club) == (20, 1.0, 3.0)


def test_the_keepers_scans_have_twenty_rupees_a_day_of_their_own():
    assert Limits().rupees_for_scans == 20.0 and parsed(["--rupees-for-scans", "30"]).rupees_for_scans == 30.0
