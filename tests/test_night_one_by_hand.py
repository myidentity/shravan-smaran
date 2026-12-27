"""Milestone One of the first book: its lines that were put right by hand, and that no other line changed with them."""

import hashlib

import pytest

from book.checks import fault_in
from book.names import names_for
from book.night import lines_in
from tests.by_hand import as_it_was, by_hand

BY_HAND = {"en": [252, 253], "kn": [252, 253]}
AS_SARVAM_LEFT_IT = {  # the whole of Night One in that language, after the last paid pass
    "en": "0543130c0bf127a651ad84c322b331df8701189eb67396e2959512741efe5633",
    "kn": "57759e9c40874642ba770b90949eddbecce16a963a2f0c24faf2dff218adf818",
}
THE_MARATHI = "1f34f54c5a0f820f07184f1213fc50be9aa0cdaa5186c03da4795f9ceb867433"
POINTS_BACK = {"en": {"that", "so", "far", "introduction", "before"}, "kn": {"ಆ", "ಈ", "ಸಂಬಂಧದ", "ಇಲ್ಲಿಯವರೆಗೆ", "ಇದೊಂದು", "ಪೀಠಿಕೆಯಷ್ಟೇ"}}


@pytest.mark.parametrize("language", BY_HAND)
def test_these_lines_and_no_other_were_put_right_by_hand(language):
    """Taken back, they give the text to the letter as Sarvam's model left it."""
    changed, lines = by_hand(language), lines_in(language)
    before = "".join(f"{number}\t{line}\n" for number, line in as_it_was(language).items())
    assert sorted(changed) == BY_HAND[language] and all(lines[number] == now != was for number, (was, now) in changed.items())
    assert hashlib.sha256(before.encode("utf-8")).hexdigest() == AS_SARVAM_LEFT_IT[language]


def test_the_marathi_is_what_it_was():
    whole = "".join(f"{number}\t{line}\n" for number, line in lines_in("mr").items())
    assert hashlib.sha256(whole.encode("utf-8")).hexdigest() == THE_MARATHI


@pytest.mark.parametrize("language", BY_HAND)
def test_a_line_put_right_by_hand_passes_every_check_of_the_book(language):
    marathi, lines = lines_in("mr"), lines_in(language)
    assert [fault_in(number, lines[number], language, marathi, names_for(language)) for number in BY_HAND[language]] == [None] * len(BY_HAND[language])


@pytest.mark.parametrize(("language", "vow"), [("en", "the Savitri vow"), ("kn", "ಸಾವಿತ್ರಿ ವ್ರತ")])
def test_the_first_words_anybody_hears_point_back_at_nothing(language, vow):
    """The app reads the book from 252 on: "about that" would be about line 251, which it reads to nobody."""
    first, second = (lines_in(language)[number] for number in (252, 253))
    said = {word.strip(".,!?").lower() for word in f"{first} {second}".split()}
    assert vow in first and not said & POINTS_BACK[language]
