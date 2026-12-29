"""The numbers of what may be used up: one option for each, and the same ones for the server and for the worker."""

import argparse
from dataclasses import astuple, fields, replace

import pytest

from book.sarvam import Plain
from server.limits import DIRECTIONS, WHAT, Limits, add_limits, as_options, holds_for, limits_of
from worker.aloud_wordings import WORDINGS


def parsed(options):
    parser = argparse.ArgumentParser()
    add_limits(parser)
    return limits_of(parser.parse_args(options))


def test_without_an_option_every_number_is_the_usual_one():
    assert parsed([]) == Limits()


def test_every_number_has_an_option_that_another_program_understands():
    languages = {name: "en,kn,hi" for name in ("languages", "languages_of_clubs", "languages_of_talks", "languages_of_evenings")}
    other = replace(Limits(*("kn,mr" if isinstance(value, str) else value + 1 for value in astuple(Limits()))), put_across="kn-en", only_typed_in="hi:koti_chennaya", **languages)
    assert parsed(as_options(other)) == other and len(as_options(other)) == 2 * len(fields(Limits))


def test_the_languages_in_which_only_the_book_answers():
    assert Limits().only_the_book() == () and parsed(["--only-the-book-in", "kn,mr"]).only_the_book() == ("kn", "mr")
    assert parsed(["--only-the-book-in", "kn,hi:koti_chennaya"]).only_the_book() == ("kn", "hi:koti_chennaya")


@pytest.mark.parametrize("wrong", ["hi:koti", "hi:", "hindi:koti_chennaya", "koti_chennaya:hi"])
def test_a_book_that_there_is_not_is_refused_and_not_passed_over(wrong):
    """Else an answer would go on being shown in the one book in which it must not be."""
    with pytest.raises(Plain, match="is neither"):
        parsed(["--only-the-book-in", wrong])


def test_the_books_that_are_asked_in_writing_only_each_in_one_language():
    assert Limits().only_typed() == parsed([]).only_typed() == ()
    both = parsed(["--only-typed-in", "hi:koti_chennaya,hi:hungry_stones"])
    assert both.only_typed() == ("hi:koti_chennaya", "hi:hungry_stones") and parsed(as_options(both)) == both


@pytest.mark.parametrize("wrong", ["hi", "hi:koti", "hi:", "hindi:koti_chennaya", "koti_chennaya:hi", "hi:koti_chennaya,kn", "hi:koti_chennaya;hi:hungry_stones"])
def test_what_is_no_book_in_a_language_is_refused_in_one_plain_sentence(wrong):
    with pytest.raises(Plain) as refused:
        parsed(["--only-typed-in", wrong])
    assert "--only-typed-in" in str(refused.value) and "hi:koti_chennaya" in str(refused.value) and "\n" not in str(refused.value)


@pytest.mark.parametrize(("codes", "language", "book", "holds"), [
    ((), "hi", "koti_chennaya", False), (("hi:koti_chennaya",), "hi", "koti_chennaya", True), (("hi:koti_chennaya",), "hi", "hungry_stones", False), (("hi:koti_chennaya",), "kn", "koti_chennaya", False),
    (("hi",), "hi", "hungry_stones", True), (("kn", "hi:hungry_stones"), "hi", "hungry_stones", True), (("kn",), "en", "shyamchi_aai", False),
])  # fmt: skip
def test_whether_one_of_them_holds_for_a_book_in_a_language(codes, language, book, holds):
    assert holds_for(codes, language, book) is holds


def test_the_languages_in_which_svaram_puts_nobody_right_by_itself():
    assert parsed([]).only_when_asked() == (), "in the last measure no harmless remark was corrected (README)"
    assert parsed(["--only-when-asked-in", "kn"]).only_when_asked() == ("kn",) and parsed(["--only-when-asked-in", ""]).only_when_asked() == ()


def test_the_directions_in_which_what_is_said_aloud_is_put_onto_the_others_pages():
    """Between English and Kannada unless somebody says otherwise, into Hindi where it is named; with nothing there it is switched off. From Hindi it can be switched on by nobody."""
    assert Limits().put_across == "kn-en,en-kn" and set(parsed([]).directions()) == {("kn", "en"), ("en", "kn")}
    assert DIRECTIONS == ("kn-en", "en-kn", "en-hi", "kn-hi") and set(parsed(["--put-across", ",".join(DIRECTIONS)]).directions()) == {tuple(one.split("-")) for one in DIRECTIONS} < set(WORDINGS)
    assert parsed(["--put-across", "en-kn"]).directions() == (("en", "kn"),) and parsed(["--put-across="]).directions() == parsed(["--put-across", ""]).directions() == ()


def test_the_languages_that_may_be_chosen_are_english_and_kannada_unless_somebody_says_otherwise():
    usual, more = parsed([]), parsed(["--languages", "en,kn,hi", "--languages-of-clubs", "en,kn,hi"])
    assert usual.offered() == usual.offered_in("clubs") == usual.offered_in("talks") == usual.offered_in("evenings") == ("en", "kn")
    assert more.offered() == more.offered_in("clubs") == ("en", "kn", "hi") and more.offered_in("talks") == more.offered_in("evenings") == ("en", "kn")
    assert parsed(["--languages-of-talks", "en,kn,hi"]).offered_in("talks") == ("en", "kn"), "nowhere may somebody choose what is not offered at all"


@pytest.mark.parametrize("option", ["--languages", "--languages-of-clubs", "--languages-of-talks", "--languages-of-evenings"])
@pytest.mark.parametrize("given", ["", "hi", "en", "en,hi", "en,kn,te", "en,kn,mr", "en kn hi", "en,kn,hi,hi"])
def test_what_leaves_out_english_or_kannada_or_names_another_is_refused_in_one_plain_sentence(option, given):
    with pytest.raises(Plain) as refused:
        parsed([option, given])
    assert option in str(refused.value) and "hi" in str(refused.value) and "\n" not in str(refused.value)


@pytest.mark.parametrize("given", ["kn", "kn,en", "kn-te", "hi-en", "kn-en,hi-kn", "en-en", "en-kn;kn-en", "off"])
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
