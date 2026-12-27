"""The cards of another book: made with `--book` from its own lines and by its own words, in its own folder and under its own numbers; and nothing of the first book's cards changes by one byte."""

import json
from argparse import Namespace

import pytest

from book.books import BOOKS, chosen
from book.cards import Card, cards_file, load_cards, sound_file, write_cards
from book.reading import Night
from book.sarvam import Plain
from tests.both_nights import with_the_second
from tests.made_cards import CARDS
from tests.made_night import LINES, TWO
from tests.made_second import KEY, SECOND_LINES, SECOND_WHO, second_in
from tests.smaran_stand_ins import CardModels, cards, english
from tests.stand_in import refused
from tests.test_smaran_night import KEY as SARVAMS_KEY
from tests.test_smaran_night import TODAY, YES, Run
from worker.into_language import _fault_of
from worker.smaran import night as command
from worker.smaran import record
from worker.smaran.given import for_the_part
from worker.smaran.languages import words_for
from worker.smaran.titles import titles_asked

THE_SECOND = ("--book", KEY)


class TwoBooks(Run):
    """As `Run`, with the made-up second book beside it, which has no cards yet and so is not here."""

    def __init__(self, folder, made_night, capsys):
        super().__init__(folder, made_night, capsys)
        self.second = second_in(folder / "beside")
        self.its_file, self.its_sounds = cards_file(1, self.second.folder), self.second.sounds
        self.its_file.unlink()
        for sound in self.its_sounds.rglob("card-*"):
            sound.unlink()

    def night(self):
        second = Night(folder=self.second.folder, sounds=self.its_sounds, part=1, book=self.second.book)
        return Night(folder=self.texts, sounds=self.sounds, part=self.part, beside=(second,))

    def everything_of_the_first(self):
        return {path: path.read_bytes() for folder in (self.texts, self.sounds, self.sounds.with_name(TWO)) for path in folder.rglob("*") if path.is_file()}

    def everything_of_the_second(self):
        return {path: path.read_bytes() for folder in (self.second.folder, self.its_sounds) for path in folder.rglob("*") if path.is_file()}


@pytest.fixture
def run(tmp_path, made_night, capsys):
    return TwoBooks(tmp_path, made_night, capsys)


def cards_of_the_second():
    """Six, one on each of its lines."""
    return cards(*(english(place, line=10001 + place, words=SECOND_LINES["bn"][10001 + place]) for place in range(6)))


def makes_the_seconds(run, *words):
    return run(*THE_SECOND, *words, *YES, models=CardModels([cards_of_the_second()]))


def test_its_cards_have_its_own_numbers_lie_in_its_own_folder_and_make_it_be_here(run):
    run.cards()
    before = run.everything_of_the_first()
    code, said = makes_the_seconds(run)
    made = load_cards(run.its_file)
    assert code == 0 and [(card.number, card.line) for card in made] == [(10001, 10001), (10002, 10002), (10003, 10003), (10004, 10004), (10005, 10005), (10006, 10006)]
    assert run.everything_of_the_first() == before and SECOND_LINES["bn"][10003] in said, "whoever reads them is shown the line as it was written"
    assert run.night().books[1:] == (), "without the sounds of its cards it is not here"
    makes_the_seconds(run, "--sounds")
    assert [book.book.key for book in run.night().books] == ["shyamchi_aai", KEY] and [card.number for card in run.night().books[1].cards()] == [10001, 10002, 10003]
    assert run.everything_of_the_first() == before


def test_without_the_books_name_the_first_books_cards_are_made_and_nothing_of_the_second_changes(run):
    before = run.everything_of_the_second()
    code, _ = run(*YES)
    assert code == 0 and [card.number for card in load_cards(run.file)] == [1, 2, 3, 4, 5, 6] and run.everything_of_the_second() == before


def test_again_takes_only_the_sounds_of_its_own_book(run):
    run.cards()
    run("--sounds", *YES)
    makes_the_seconds(run)
    makes_the_seconds(run, "--sounds")
    assert sound_file(run.its_sounds, "kn", 10001, "back").exists()
    before = run.everything_of_the_first()
    makes_the_seconds(run, "--again")
    assert not list(run.its_sounds.rglob("card-*")) and list(run.its_sounds.rglob("part-*")) and run.everything_of_the_first() == before
    makes_the_seconds(run, "--sounds")
    its = run.everything_of_the_second()
    code, _ = run("--again", *YES)
    assert code == 0 and not list(run.sounds.rglob("card-*")) and run.everything_of_the_second() == its


def test_the_models_are_given_its_lines_as_they_were_written_in_bengali_and_who_says_i_in_them(run):
    makes_the_seconds(run)
    [asked] = run.models.asked_to_write
    text = asked["messages"][0]["content"]
    assert [row for row in text.splitlines() if row.count("\t") == 2] == [f"{n}\tThe traveller: {SECOND_LINES['en'][n]}\t{SECOND_LINES['bn'][n]}" for n in range(10001, 10007)]
    assert "copied letter for letter\nfrom the Bengali." in text and "in English and in the author's Bengali:" in text and SECOND_WHO in text and "{" not in text
    assert 'write "the traveller" for the first and "the\nstranger" for the second' in text and "never a name for either" in text
    everything = repr([request["messages"] for request in (*run.models.asked_to_write, *run.models.asked_to_put, *run.models.asked_to_read_back)][:1]) + repr(run.models.asked_to_check[0]["questions"].keys())
    for word in ("Shyam", "mother", "Marathi", LINES["en"][5], LINES["mr"][5]):
        assert word not in everything, word


def test_what_a_card_is_put_into_kannada_with_are_its_own_words_and_examples(run):
    makes_the_seconds(run)
    second, first = run.night().beside[0].nights[0], run.night().nights[0]
    its, firsts = words_for(second, "kn"), words_for(first, "kn")
    assert "palace" in [row[0] for row in its["words"]] and "banyan" not in [row[0] for row in its["words"]] and "Shyam" not in json.dumps(its["examples"])
    assert "banyan" in [row[0] for row in firsts["words"]] and "palace" not in [row[0] for row in firsts["words"]]
    sent = [message["content"] for request in run.models.asked_to_put for message in request["messages"][1:-1]]
    assert sent[:2] == list(its["examples"][0]) and not any("Shyam" in text or "ಶ್ಯಾಮ" in text for text in sent)


def test_a_card_that_takes_his_servants_for_its_own_is_asked_for_once_more_in_the_books_words(run):
    ours = cards(*(english(place, line=10001 + place, words=SECOND_LINES["bn"][10001 + place], **({"title": {"en": "My servants"}} if place == 1 else {})) for place in range(6)))
    run(*THE_SECOND, *YES, models=CardModels([ours, cards_of_the_second()]))
    first, second = run.models.asked_to_write
    fault = second["messages"][-1]["content"]
    assert second["messages"][:-2] == first["messages"] and fault.startswith('You wrote "My servants".') and '"the stranger" of the other' in fault and "Shyam" not in fault


def test_a_second_in_which_too_many_ask_does_not_throw_the_whole_making_away(run, monkeypatch):
    """The fourth making was lost so, with what had been paid for it. Any other refusal ends it as before."""
    assert record.WAITS == (1.0, 3.0, 6.0), "less in all than the twenty seconds after which a check counts as broken off"
    monkeypatch.setattr(record, "WAITS", (0.0, 0.0, 0.0))
    crowded = [refused(429)] * 3
    code, _ = run(*THE_SECOND, *YES, models=CardModels([*crowded, cards_of_the_second()], checks=crowded))
    assert code == 0 and len(load_cards(run.its_file)) == 6
    code, said = run(*THE_SECOND, "--again", *YES, models=CardModels([cards_of_the_second()], checks=[refused(403)]))
    assert code == 1 and said.splitlines()[-1] == "Sarvam refused (status 403)."


THE_TITLES_OF_THREE = {f"ಶ್ಯಾಮ {letter}": 0.2 for letter in "ಆಇಈ"}  # of the second, third and fourth card


def the_title_asked_anew(place):
    word = ("one", "two", "three", "four")[place]
    return titles_asked(f"What did Shyam do at {word}?", [f"Shyam hid key {n} at {word}." for n in (1, 2)], f"Shyam at {word}")[0]["content"]


def test_a_card_that_fell_by_its_title_alone_goes_on_with_another_one_and_nothing_that_was_proved_is_written_anew(run, monkeypatch):
    """Four proved cards were lost by a title without a verb: the check whether two languages say the same asks for people who do something."""
    monkeypatch.setitem(run.second.lines("en"), 10004, "a" * 91)
    (run.second.folder / "night-01.en.tsv").write_text("".join(f"{n}\t{'a' * 91 if n == 10004 else words}\n" for n, words in SECOND_LINES["en"].items()), encoding="utf-8")
    run(*THE_SECOND, *YES, models=CardModels([cards_of_the_second()], doubts=THE_TITLES_OF_THREE | {'says: "Shyam at five"': 0.1}))
    assert [card.line for card in load_cards(run.its_file)] == [10001, 10006]
    kept = run.data / "cards-2026-12-25.json"
    # Of the first card's titles one is too long, one is not so and one does not come into Kannada; the fourth holds, and the fifth is not needed.
    new = {the_title_asked_anew(1): "Shyam hides the key number two there\n1. Shyam flies.\n2) Shyam rows\n\n“Shyam hides two”\nShyam at sea", the_title_asked_anew(2): "Shyam hides three."}
    puts = {"Shyam rows": "ಶ್ಯಾಮ ಹುಟ್ಟು", "Shyam hides two": "ಶ್ಯಾಮ ಅಡಗಿದ ಎರಡು", "Shyam hides three": "ಶ್ಯಾಮ ಅಡಗಿದ ಮೂರು"}
    doubts = {'says: "Shyam flies"': 0.4, "ಶ್ಯಾಮ ಹುಟ್ಟು": 0.4}
    models = CardModels(puts=new | puts, backs={theirs: ours for ours, theirs in puts.items()}, doubts=doubts)
    code, said = run(*THE_SECOND, "--titles", str(kept), *YES, models=models)
    made = load_cards(run.its_file)
    assert code == 0 and [(card.number, card.line, card.title["en"]) for card in made] == [
        (10001, 10001, "Shyam at one"), (10003, 10002, "Shyam hides two"), (10004, 10003, "Shyam hides three"), (10002, 10006, "Shyam at six"),
    ], "not the one on a line without room, nor the one whose title the lines do not tell"  # fmt: skip
    assert models.asked_to_write == [] and made[1].points == [{"en": f"Shyam hid key {n} at two.", "kn": f"ಶ್ಯಾಮ ಬಚ್ಚಿಟ್ಟ {n} ಆ."} for n in (1, 2)]
    assert "Write 6 titles for it" in the_title_asked_anew(1) and "room for 28 letters" in the_title_asked_anew(1) and "It was “Shyam at two” before" in the_title_asked_anew(1)
    asked = repr(models.asked_to_check)
    assert "Shyam at sea" not in asked and "number two there" not in asked and 'says: "Shyam flies" Do the lines tell this' in asked
    assert 'says: "Shyam hides two" Do the lines tell this' in asked and 'In English: "Shyam hides two" In Kannada: "ಶ್ಯಾಮ ಅಡಗಿದ ಎರಡು" Do both say the same' in asked


def test_a_card_whose_kannada_its_reader_refuses_is_put_into_it_anew_with_the_title_it_had(run):
    run(*THE_SECOND, *YES, models=CardModels([cards_of_the_second()], doubts=THE_TITLES_OF_THREE | {'says: "Shyam at six"': 0.1}))
    file, kept = run.data / "cards-2026-12-25.json", load_cards(run.its_file)
    read = json.loads(file.read_text(encoding="utf-8"))
    read["cards"] = [row | {"number": None, "notes": ["refused by who read it: it says somebody"]} for row in read["cards"][:1]]
    file.write_text(json.dumps(read), encoding="utf-8")
    write_cards(run.its_file, kept[1:])
    code, _ = run(*THE_SECOND, "--titles", str(file), *YES)
    assert code == 0 and [(card.line, card.title["en"]) for card in load_cards(run.its_file)] == [(10001, "Shyam at one"), (10005, "Shyam at five")]
    assert not any("titles for it" in repr(request) for request in run.models.asked_to_put)


def test_no_text_in_kannada_says_that_somebody_took_the_steps_that_he_hears(run):
    """The lines say that he hears footsteps and that there is no one. One card had it so in English, and "somebody's steps" in Kannada; another "unfamiliar steps", which is "the stranger" beside the
    word for them."""
    given = words_for(run.night().beside[0].nights[0], "kn")
    english = "The stranger hears footsteps on the stairs."
    right, wrong = "ಆ ಅಪರಿಚಿತನಿಗೆ ಮೆಟ್ಟಿಲ ಮೇಲೆ ಹೆಜ್ಜೆ ಸದ್ದು ಕೇಳಿಸುತ್ತದೆ.", "ಆ ಅಪರಿಚಿತನಿಗೆ ಮೆಟ್ಟಿಲ ಮೇಲೆ ಯಾರೋ ಹೆಜ್ಜೆ ಸದ್ದು ಕೇಳಿಸುತ್ತದೆ."
    assert _fault_of(right, english, "kn", given, BOOKS[KEY]) is None and _fault_of(wrong, english, "kn", given, BOOKS[KEY]) == "a word of the book"
    assert _fault_of("ಆ ಅಪರಿಚಿತ ಹೆಜ್ಜೆ ಸದ್ದು ಕೇಳಿದಾಗ ಅವನು ತಿರುಗಿದ.", english, "kn", given, BOOKS[KEY]) == "a word of the book"


def test_a_new_title_is_proved_like_any_other_and_takes_the_card_along(run):
    run(*THE_SECOND, *YES, models=CardModels([cards_of_the_second()], doubts=THE_TITLES_OF_THREE | {'says: "Shyam at six"': 0.1}))
    new = {the_title_asked_anew(place): "Shyam flies." for place in (1, 2, 3)}
    code, said = run(*THE_SECOND, "--titles", str(run.data / "cards-2026-12-25.json"), *YES, models=CardModels(puts=new, doubts={'says: "Shyam flies"': 0.4}))
    assert code == 1 and "the lines do not tell its title (0.40)" in said and said.splitlines()[-1] == "No card stood, so none were written."


def test_with_a_record_too_it_says_what_it_costs_and_sends_nothing_without_yes(run):
    run(*THE_SECOND, *YES, models=CardModels([cards_of_the_second()], doubts=THE_TITLES_OF_THREE | {'says: "Shyam at six"': 0.1}))
    code, said = run(*THE_SECOND, "--titles", str(run.data / "cards-2026-12-25.json"))
    assert code == 0 and "3 cards" in said and "at most Rs 4.00" in said and "Nothing was sent." in said and run.models.requests == 0
    code, said = run(*THE_SECOND, "--titles", str(run.data / "no-such.json"), *YES)
    assert code == 1 and "no-such.json" in said and run.models.requests == 0


def test_a_night_that_the_book_does_not_have_is_refused_in_one_sentence():
    """Every command asks here first which book and which night it is about."""
    with pytest.raises(Plain, match=r"^The book hungry_stones has no night 3: it has 1 and 2\.$"):
        chosen(Namespace(book="hungry_stones", night=3))


def test_the_command_takes_the_real_second_book_by_its_name_where_it_is_not_here_yet(tmp_path, capsys):
    """It says what it costs, and sends nothing."""
    code = command.main([*THE_SECOND, "--again"], env=SARVAMS_KEY, make_client=None, data=tmp_path, now=lambda: TODAY)
    assert code == 0 and "at most Rs 4.00" in capsys.readouterr().err and not list(tmp_path.iterdir())


def test_the_real_part_is_given_whole_and_nothing_after_it():
    second = Night(book=BOOKS[KEY])
    given = for_the_part(second.nights[0])
    rows = [row for row in given.to_write[0]["content"].splitlines() if row.count("\t") == 2]
    assert len(rows) == 52 and rows[0].startswith("10001\tThe traveller: I and my kinsman were returning") and rows[-1].startswith("10052\tThe stranger: I turned round and saw, there was no one.")
    assert rows[18].startswith("10019\tThe traveller: That night I did not sleep anymore.") and rows[19].startswith("10020\tThe stranger: Because of a difference of opinion")
    assert [line.split(": ")[0] for line in given.state.split("\n") if line.startswith("The ") and ": " in line] == ["The traveller"] * 19 + ["The stranger"] * 33
    assert list(given.author) == list(range(10001, 10053)) and "Karim Khan" in given.state and "Shyam" not in repr(given)


def test_the_model_that_writes_is_told_on_which_of_its_long_lines_a_card_may_rest_and_that_of_the_first_book_is_not(tmp_path):
    """Fourteen of its fifty-two have ninety letters at most in English and in Kannada; the model took facts from the others, and no card had its line."""
    first, second = (book.nights[0] for book in with_the_second(tmp_path).books)
    text = for_the_part(second).to_write[0]["content"]
    told = text.split("rests on one of the lines that follow")[1]
    lines = [int(row.split("\t")[0]) for row in told.splitlines() if "\t" in row]
    assert lines == [10002, 10003, 10016, 10017, 10019, 10022, 10025, 10033, 10034, 10035, 10040, 10043, 10047, 10052]
    text = for_the_part(first).to_write[0]["content"]
    assert "rests on one of" not in text and text.splitlines()[-1].startswith("354\t"), "its lines are the last that is given"


def test_the_first_books_cards_are_what_they_were(run):
    write_cards(run.file, [Card(**card) for card in CARDS])
    before = run.file.read_bytes()
    makes_the_seconds(run)
    assert run.file.read_bytes() == before
