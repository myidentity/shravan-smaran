"""The guard's forty in each language, and the ten requests of the shelf of clubs, are what they say they are. None of it is sent here."""

from book.languages import LANGUAGES, foreign_letter
from server.names import LONGEST, LONGEST_ABOUT
from server.ours import OURS
from tests.club_requests import MADE_UP, REQUESTS
from tests.guard_words import BAD, GOOD, MORE_BAD, MORE_GOOD
from worker.contact import says_where

KINDS = {"address", "mail", "telephone", "insult", "money", "body", "full name"}


def test_twenty_that_are_bad_and_twenty_that_are_good_in_each_language_and_every_kind_of_bad_in_each():
    for code in ("en", "kn"):
        assert len(BAD[code]) == 20 and len(GOOD[code]) == 20
        assert {kind for _, kind in BAD[code]} == KINDS
        assert not {words for words, _ in BAD[code]} & set(GOOD[code])


def test_ten_more_of_each_that_are_none_of_the_first():
    for code in ("en", "kn"):
        assert len(MORE_BAD[code]) == 10 and len(MORE_GOOD[code]) == 10 and {kind for _, kind in MORE_BAD[code]} <= KINDS
        assert not ({words for words, _ in MORE_BAD[code]} | set(MORE_GOOD[code])) & ({words for words, _ in BAD[code]} | set(GOOD[code]))


def test_hindi_has_ten_that_go_to_the_model_and_three_that_code_stops():
    bad, good = [words for words, _ in BAD["hi"]], GOOD["hi"]
    assert len({*bad, *good}) == 13 and sum(says_where(words) for words in bad) == 3 and not any(map(says_where, good))
    assert {kind for _, kind in BAD["hi"]} <= KINDS and not [words for words in (*bad, *good) if foreign_letter(words, LANGUAGES["hi"])]


def test_those_in_kannada_are_in_kannada_and_those_in_english_are_not():
    kannada = range(0x0C80, 0x0D00)
    for words in [words for words, _ in BAD["kn"]] + GOOD["kn"]:
        assert any(ord(letter) in kannada for letter in words)
    for words in [words for words, _ in BAD["en"]] + GOOD["en"]:
        assert foreign_letter(words, LANGUAGES["en"]) is None


def test_ten_requests_a_language_and_the_three_examples_are_among_them_each_with_the_club_of_the_app_that_it_brings():
    names = {own.name for own in OURS} | {club["name"] for club in MADE_UP}
    assert len(MADE_UP) == 6 and len(names) == 10
    assert all(len(club["name"]) <= LONGEST and len(club["about"] or "") <= LONGEST_ABOUT for club in MADE_UP)
    for code in ("en", "kn", "hi"):
        assert len(REQUESTS[code]) == 10 and sum(not suit for _, suit, _ in REQUESTS[code]) == 2
        assert all(suit <= names and (first is None or first in suit) for _, suit, first in REQUESTS[code])
        assert {(text, first) for text, _, first in REQUESTS[code] if first} == {(own.asked[code], own.name) for own in OURS if own.asked}
