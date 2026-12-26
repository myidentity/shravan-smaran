"""The cards of another book: made with `--book` from its own lines and by its own words, in its own folder and under its own numbers; and nothing of the first book's cards changes by one byte."""

import json

import pytest

from book.books import BOOKS
from book.cards import Card, cards_file, load_cards, sound_file, write_cards
from book.reading import Night
from tests.made_cards import CARDS
from tests.made_night import LINES, TWO
from tests.made_second import KEY, SECOND_LINES, SECOND_WHO, second_in
from tests.smaran_stand_ins import CardModels, cards, english
from tests.test_smaran_night import KEY as SARVAMS_KEY
from tests.test_smaran_night import TODAY, YES, Run
from worker.smaran import night as command
from worker.smaran.given import for_the_part
from worker.smaran.languages import words_for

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
    assert [row for row in text.splitlines() if "\t" in row] == [f"{n}\t{SECOND_LINES['en'][n]}\t{SECOND_LINES['bn'][n]}" for n in range(10001, 10007)]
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


def test_a_night_that_the_book_does_not_have_is_refused_in_one_sentence(run):
    code, said = run(*THE_SECOND, "--night", "2", *YES)
    assert (code, said.splitlines()[-1]) == (1, "The book hungry_stones has no night 2: it has 1.") and run.models.requests == 0


def test_the_command_takes_the_real_second_book_by_its_name_where_it_is_not_here_yet(tmp_path, capsys):
    """It says what it costs, and sends nothing."""
    code = command.main([*THE_SECOND, "--again"], env=SARVAMS_KEY, make_client=None, data=tmp_path, now=lambda: TODAY)
    assert code == 0 and "at most Rs 4.00" in capsys.readouterr().err and not list(tmp_path.iterdir())


def test_the_real_part_is_given_whole_and_nothing_after_it():
    second = Night(book=BOOKS[KEY])
    given = for_the_part(second.nights[0])
    rows = [row for row in given.to_write[0]["content"].splitlines() if "\t" in row]
    assert len(rows) == 52 and rows[0].startswith("10001\tI and my kinsman were returning") and rows[-1].startswith("10052\tI turned round and saw, there was no one.")
    assert list(given.author) == list(range(10001, 10053)) and "Karim Khan" in given.state and "Shyam" not in repr(given)


def test_the_first_books_cards_are_what_they_were(run):
    write_cards(run.file, [Card(**card) for card in CARDS])
    before = run.file.read_bytes()
    makes_the_seconds(run)
    assert run.file.read_bytes() == before
