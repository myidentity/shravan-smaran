"""Milestone One of the first book: its lines that were put right by hand, and that no other line changed with them."""

import hashlib
import json
import re

import pytest

from book.books import FIRST
from book.checks import fault_in
from book.names import names_for
from book.night import lines_in, times_file
from book.speaks import speaks_file
from tests.by_hand import as_it_was, by_hand

BY_HAND = {
    "en": [252, 253, 263, 265, 273, 274, 275],
    "kn": [252, 253, 261, 265, 266, 270, 276, 340],
    "hi": [252, 253, 256, 257, 258, 261, 264, 265, 266, 270, 271, 276, 277, 281, 285, 287, 288, 290, 291, 292, 293, 294, 295, 298, 299, 302, 303, 305, 307]
    + [310, 312, 315, 316, 317, 318, 319, 321, 322, 323, 325, 328, 332, 333, 335, 339, 340, 341, 345, 348, 349, 353],
}
AS_SARVAM_LEFT_IT = {  # all of Night One that there is in that language, after the last paid pass
    "en": "0543130c0bf127a651ad84c322b331df8701189eb67396e2959512741efe5633",
    "kn": "57759e9c40874642ba770b90949eddbecce16a963a2f0c24faf2dff218adf818",
    "hi": "b7db92d29fd41f693aad64644f80396ea1207253e94ada1070a86adc7890ea16",  # but that ड़ in line 259 is two letters, as in all the others
}
THE_MARATHI = "1f34f54c5a0f820f07184f1213fc50be9aa0cdaa5186c03da4795f9ceb867433"
LASTED = {  # how long each line from 252 on had lasted, the silence after it with it, in hundredths of a second, before these lines were said anew
    "en": """344 330 361 282 274 426 724 454 269 385 187 184 429 450 225 241 503 159 529 684 158 348 86 276 617 631 198 432 187 418 388 441 101 256 115
    492 255 348 124 322 189 288 322 288 104 233 339 591 410 443 500 343 330 545 179 412 608 203 548 163 320 114 207 661 389 289 626 395 336 385 372 238
    147 736 289 463 686 287 275 614 1242 962 263 419 258 468 142 453 280 481 567 102 300 159 216 191 246 262 123 119 791 364 526""",
    "kn": """454 335 475 266 353 361 731 408 310 458 134 236 399 422 269 274 520 216 608 750 143 374 124 281 772 516 222 434 217 584 473 665 125 299 132
    339 157 390 215 233 365 276 392 390 153 346 292 585 325 362 525 412 366 509 155 503 662 171 585 173 253 116 196 895 394 364 820 433 342 462 367 359
    137 771 365 421 716 335 429 685 1538 1016 268 520 185 512 167 451 280 534 521 104 370 230 395 128 331 474 137 132 883 534 693""",
}
POINTS_BACK = {"en": {"that", "so", "far", "introduction", "before"}, "kn": {"ಆ", "ಈ", "ಸಂಬಂಧದ", "ಇಲ್ಲಿಯವರೆಗೆ", "ಇದೊಂದು", "ಪೀಠಿಕೆಯಷ್ಟೇ"}, "hi": {"इसी", "उसी", "अब", "तक", "प्रस्तावना"}}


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


@pytest.mark.parametrize(("language", "vow"), [("en", "the Savitri vow"), ("kn", "ಸಾವಿತ್ರಿ ವ್ರತ"), ("hi", "सावित्री व्रत")])
def test_the_first_words_anybody_hears_point_back_at_nothing(language, vow):
    """The app reads the book from 252 on: "about that" would be about line 251, which it reads to nobody."""
    first, second = (lines_in(language)[number] for number in (252, 253))
    said = {word.strip(".,!?").lower() for word in f"{first} {second}".split()}
    assert vow in first and not said & POINTS_BACK[language]


MARKS = ('"', "'")


def test_in_hindi_he_and_his_mother_call_each_other_what_a_mother_and_a_son_do():
    """She says तू to him and never तुम, he तुम to her; and each has the verbs of a woman or of a boy."""
    lines = lines_in("hi")
    hers = " ".join(lines[number] for number in (*range(264, 268), *range(276, 282), *range(287, 296), *range(306, 325), 348, 349))
    hers += next(words for who, words in json.loads(speaks_file(2, FIRST.folder).read_text(encoding="utf-8"))["325"]["hi"] if who == "mother")
    his = " ".join(lines[number] for number in (*range(261, 264), 285, *range(298, 303), *range(336, 346)))
    assert "तू " in hers and not re.search(r"तुम|देखो|जाऊंगा|करूँगा", hers) and "तुम्हारे" in his and not re.search(r"तू |तेर|जाऊँगी|जाऊंगी", his)


def test_who_speaks_is_said_in_the_text_too():
    """Around line 274 the quotation marks had the boy ask the wrong thing and gave the storyteller's words to him: what he asks is his, and "I said." is told."""
    lines = lines_in("en")
    assert lines[273].startswith(MARKS) and lines[273].endswith(MARKS) and "have I ever" in lines[273]
    assert not lines[274].startswith(MARKS) and not lines[274].endswith(MARKS)
    assert "'" in lines[275] and not lines[275].endswith(MARKS) and lines[281].endswith("'"), "her words go on up to 281, where the mark is closed"
    assert not any(word in lines_in("kn")[number] for number in BY_HAND["kn"] for word in ("ಅಯ್ಯಾ", "ಏನು ತಾಯಿ", "ಬಂಧಿಸಿ"))


@pytest.mark.parametrize("language", LASTED)
def test_no_other_line_was_said_anew(language):
    """A line that is said once more never lasts as long as before, to the hundredth of a second."""
    times = json.loads(times_file(language, 2).read_text(encoding="utf-8"))
    starts = [*times["starts"].values(), times["seconds"]]
    lasts = {int(number): 100 * (end - start) for number, start, end in zip(times["starts"], starts, starts[1:])}
    before = dict(zip(range(252, 355), map(int, LASTED[language].split()), strict=True))
    assert list(lasts) == list(before) and [number for number in lasts if abs(lasts[number] - before[number]) > 1] == BY_HAND[language]
