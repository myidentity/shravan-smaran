"""The table of the books: a line says its book by its number, every command that takes a night takes a book, and the first book is as it was. The numbers are
written out here. The second book of these tests is made up (`made_book.py`)."""

import hashlib
import json
from argparse import Namespace

import pytest

from book import cut, ear, fetch, find_names, made, night, prompts, record, rows, sample, text
from book.books import BOOKS, FIRST, book_of
from book.cards import Card, cards_file
from book.languages import LANGUAGES
from book.names import load_names, names_file, names_for, names_in
from book.one_night import OneNight
from book.pictures import pictures_file
from book.reading import WORDS
from book.sarvam import Plain
from book.sound import wav
from tests.made_book import ENGLISH, KANNADA, KEY, LINES, WRITTEN, lay, of_the_first, wiki
from tests.stand_in import StandIn, never_called, written
from worker.smaran.night import Command

SECOND = ["--book", "hungry_stones"]


def test_there_are_three_books_and_a_books_key_is_the_name_of_its_folder():
    assert list(BOOKS) == ["shyamchi_aai", "hungry_stones", "koti_chennaya"] and FIRST is BOOKS["shyamchi_aai"]
    assert [book.folder.name for book in BOOKS.values()] == list(BOOKS) and [book.original for book in BOOKS.values()] == ["mr", "bn", "kn"]


def test_a_line_says_its_book_by_its_number():
    """The first keeps 1 to 9999, the second begins at 10001, the third at 20001; 0, 10000 and 20000 are where somebody stands who has not begun."""
    assert [book_of(line).key for line in (0, 1, 463, 464, 9999)] == ["shyamchi_aai"] * 5
    assert [book_of(line).key for line in (10000, 10001, 10463, 19999)] == ["hungry_stones"] * 4
    assert [book_of(line).key for line in (20000, 20001, 20088)] == ["koti_chennaya"] * 3
    assert [book.line for book in BOOKS.values()] == [1, 10001, 20001] and [book.number for book in BOOKS.values()] == [1, 2, 3]


def test_the_second_book_begins_at_10001_and_not_after_463():
    one = BOOKS["hungry_stones"].nights
    assert list(one) == [1, 2] and one[1].lines[0] == 10001 and all(one[night].parts == {1: one[night].lines} and one[night].read == 1 for night in one)
    assert all(book_of(line) is book for book in BOOKS.values() for of_it in book.nights.values() for line in (of_it.lines[0], of_it.lines[-1]))


def test_a_row_may_have_a_number_of_five_digits_and_no_more():
    assert rows.rows_in("10001\tThe first.\n99999 The last.") == ({10001: "The first.", 99999: "The last."}, {})
    assert rows.rows_in("100001\tToo many.") == ({}, {})


# The first book is as it was


AS_BEFORE = [code for code in find_names.SCRIPTS if code != "hi"]


def every_prompt():
    """Everything the model is told for the first book: each batch of both nights, in every language but Hindi, which has words of its own since Night Two is in it."""
    for number in night.NIGHTS:
        marathi = night.lines_in("mr", night=number)
        for some in rows.batches(marathi):
            given = rows.as_rows(marathi, some)
            for code in AS_BEFORE:
                names = names_in(some, marathi, names_for(code))
                yield prompts.translate_task(code, some, names, given, from_english=code != "en", night=number)
                yield prompts.translate_request(given, "" if code == "en" else "1\tx", "around", {some[0]: "wrong"})
                yield prompts.second_read_task(code, names, given, doubted=False, night=number)
                yield prompts.second_read_task(code, names, given, doubted=True, night=number)
                yield prompts.second_read_request(given, "1\tx", given, code, "around", {})
    yield find_names.find_task()
    yield from (find_names.spell_task(code, [1, 2]) for code in AS_BEFORE)


def test_what_the_model_is_told_for_the_first_book_is_to_the_letter_what_it_was():
    """All 1,027 of them, hashed before Hindi had words of its own; with the Hindi ones, 1,198 had been hashed when there was no second book, and were the same."""
    told = list(every_prompt())
    assert len(told) == 1027
    assert hashlib.sha256("\0".join(told).encode("utf-8")).hexdigest() == "365dc224771307408e85cf89b31f2da8ab6f9b0b26dd8498248ba6bf20efdb10"


def test_whoever_names_no_book_means_the_first():
    assert night.lines_in("en")[1] == night.lines_in("en", book=FIRST)[1] and min(night.lines_in("mr")) == 1
    assert names_file().parent.name == "shyamchi_aai" and made.made_file().parent.name == cut.frozen_file().parent.name == "shyamchi_aai"
    assert FIRST.kept_in("d", "sound", 2).as_posix() == "d/sound/night-02" and FIRST.called(2) == "Night 2"


# The second, made up


@pytest.fixture
def stones(tmp_path, monkeypatch):
    """The made-up book with its lines and texts; after each test nothing of the first book has changed."""
    before = of_the_first()
    folder = tmp_path / "hungry_stones"
    folder.mkdir()
    yield lay(monkeypatch, folder, "pages", "lines", "texts", "names")
    assert of_the_first() == before


def run(command, *said, data, client=None):
    return command.main([*said, *SECOND], env={}, make_client=(lambda env: client) if client else never_called, data=data)


def test_its_files_are_called_as_the_first_books_and_lie_in_its_own_folder(stones):
    folder = stones.folder
    assert cut.frozen_file(1, stones) == folder / "night-01.bn.tsv" and made.made_file(1, stones) == folder / "night-01.made.json"
    assert night.text_file("en", folder) == folder / "night-01.en.tsv" and night.times_file("kn", 1, folder) == folder / "night-01.kn.part-1.times.json"
    assert cards_file(1, folder) == folder / "night-01.part-1.cards.json" and pictures_file(1, folder) == folder / "night-01.part-1.pictures.json"
    assert stones.kept_in("d", "sound", 1).as_posix() == "d/sound/hungry_stones/night-01" and stones.kept_in("d", "names").as_posix() == "d/names/hungry_stones"


def test_its_lines_are_read_and_none_of_the_first_books_among_them(stones):
    assert night.lines_in("bn", book=stones) == WRITTEN == night.lines_of_the_book("bn", book=stones)
    assert night.part_in("en", 1, book=stones) == ENGLISH and night.numbers_of(1, book=stones) == LINES
    assert 10001 not in night.lines_of_the_book("en") and night.lines_in("mr", book=stones) == {}


def test_a_night_that_it_does_not_have_is_said_plainly(stones, tmp_path, capsys):
    for command in (text, record, ear):
        assert run(command, "--lang", "en", "--part", "1", "--night", "2", data=tmp_path) == 1
        assert "The book hungry_stones has no night 2: it has 1." in capsys.readouterr().err
    assert run(record, "--lang", "en", "--part", "2", data=tmp_path) == 1 and "no part 2" in capsys.readouterr().err


def test_its_pages_come_in_one_request_and_are_kept_as_they_came(stones, tmp_path):
    asked = []
    for file in (stones.folder / "source").iterdir():
        file.unlink()
    told = fetch.fetch_printing(stones, get=wiki(asked))
    [(api, titles)] = asked
    assert api == "https://example.org/api" and titles == ["বই", "পাতা:বই/৭", "পাতা:বই/৮", "পাতা:বই/৯"]
    assert (stones.folder / "source" / "7.wikitext").read_text(encoding="utf-8").startswith("<noinclude>মাথা</noinclude>\ufeff{{")
    kept = json.loads((stones.folder / "source" / "pages.json").read_text(encoding="utf-8"))
    assert kept == told and {name: page["revision"] for name, page in kept.items()} == {"title": 70, "7": 71, "8": 72, "9": 73}


def test_a_page_that_is_missing_is_said_and_nothing_is_written(stones):
    before = {file: file.read_bytes() for file in stones.folder.rglob("*") if file.is_file()}

    def without_one(api, titles):
        answer = wiki([])(api, titles)
        answer["query"]["pages"][0] = {"title": titles[-1], "missing": True}
        return answer

    with pytest.raises(Plain, match="পাতা:বই/৯"):
        fetch.fetch_printing(stones, get=without_one)
    assert {file: file.read_bytes() for file in stones.folder.rglob("*") if file.is_file()} == before


def test_the_command_cuts_it_and_writes_nothing_that_differs(stones, capsys):
    frozen = stones.folder / "night-01.bn.tsv"
    before = frozen.read_bytes()
    frozen.unlink()
    assert cut.main(SECOND) == 0 and frozen.read_bytes() == before and "night-01.bn.tsv: 7 lines, 10001 to 10007." in capsys.readouterr().err
    frozen.write_text("10001\tanother line\n", encoding="utf-8")
    assert cut.main(SECOND) == 1 and "frozen" in capsys.readouterr().err and frozen.read_text(encoding="utf-8") == "10001\tanother line\n"


def test_the_text_is_made_from_its_own_lines_with_its_own_words_a_few_at_a_time(stones, tmp_path):
    (stones.folder / "night-01.kn.tsv").unlink()
    client = StandIn([written(rows.as_rows(KANNADA)), written("OK")])
    assert run(text, "--lang", "kn", "--part", "1", "--yes", data=tmp_path, client=client) == 0
    said = ["\n".join(message["content"] for message in call["messages"]) for call in client.calls]
    assert len(said) == 2 and all("Bengali" in one and "Tagore" in one and WRITTEN[10002] in one and "রতন = ರತನ್" in one for one in said)
    assert not any(word in one for one in said for word in ("Marathi", "Shyam", "Sane Guruji"))
    assert night.lines_in("kn", book=stones) == KANNADA and stones.at_once == 7
    assert (tmp_path / "text" / "hungry_stones" / "night-01" / "kn" / "10001-10007.json").exists() and not (tmp_path / "text" / "night-01").exists()
    assert json.loads((stones.folder / "night-01.made.json").read_text(encoding="utf-8"))["languages"]["kn"]["parts"]["1"]["text"] is True


def test_it_is_put_into_no_language_in_which_its_names_are_not_spelled(stones, tmp_path, capsys):
    for code in ("ta", "bn"):
        assert run(text, "--lang", code, "--part", "1", data=tmp_path) == 1 and "English and Kannada and Hindi only" in capsys.readouterr().err


def test_its_names_are_spelled_from_its_own_list_and_kept_apart(stones, tmp_path):
    (stones.folder / "names.bn.tsv").write_text("name\tkind\tstands as\tnot in\nরতন\tperson\t\t\nকলিকাতা\tplace\t\t\nমাশুল\toffice\t\t\n", encoding="utf-8")

    class Spells(StandIn):
        def _answer(self, **request):
            self.calls.append(request)
            task = request["messages"][0]["content"]
            return written("3\tMashul" if "in English" in task else "3\tಮಾಶುಲ್" if "in Kannada" in task else "1\tरतन\n2\tकोलकाता\n3\tमाशुल")

    client = Spells([])
    assert run(find_names, "--spell", "--yes", data=tmp_path, client=client) == 0
    assert len(client.calls) == 3 and all("Bengali book" in call["messages"][0]["content"] and "भाऊ" not in call["messages"][0]["content"] for call in client.calls)
    assert [name.spelled for name in load_names(names_file(stones))][2] == {"bn": "মাশুল", "en": "Mashul", "kn": "ಮಾಶುಲ್", "hi": "माशुल"}
    assert (tmp_path / "names" / "hungry_stones" / "en.json").exists() and not (tmp_path / "names" / "en.json").exists()


def test_its_names_are_looked_for_in_its_own_lines(stones, tmp_path, capsys):
    assert run(find_names, "--find", data=tmp_path) == 0 and "the names in 7 lines" in capsys.readouterr().err


def a_beep():
    from array import array

    return wav(array("h", [9000, -9000] * 2400))


def test_its_sound_and_what_the_ear_hears_lie_in_folders_of_their_own(stones, tmp_path, monkeypatch, capsys):
    monkeypatch.setattr(record, "speak", lambda client, request, sleep, waits: a_beep())
    assert run(record, "--lang", "en", "--part", "1", "--yes", data=tmp_path, client=StandIn([])) == 0
    there = tmp_path / "sound" / "hungry_stones" / "night-01" / "en"
    assert sorted(file.name for file in there.glob("*.wav")) == [f"{number}.wav" for number in LINES] and (there / "part-1.m4a").exists()
    times = json.loads((stones.folder / "night-01.en.part-1.times.json").read_text(encoding="utf-8"))
    assert list(times["starts"]) == [str(number) for number in LINES]
    given = []
    monkeypatch.setattr(ear, "hear", lambda client, ledger, pace, sound, language, terms: given.append(terms) or "this is line")
    run(ear, "--lang", "en", "--part", "1", "--yes", data=tmp_path, client=StandIn([]))
    assert (tmp_path / "ear" / "hungry_stones" / "night-01" / "en.part-1.json").exists() and given[0] == ["Ratan", "Kolkata"] and len(given) == 4
    assert sorted(path.name for path in (tmp_path / "sound").iterdir()) == ["hungry_stones"] == sorted(path.name for path in (tmp_path / "ear").iterdir())


def test_the_small_file_and_the_sample_are_its_own(stones, monkeypatch):
    assert made.main(SECOND) == 0
    said = json.loads((stones.folder / "night-01.made.json").read_text(encoding="utf-8"))
    assert said["parts"] == {"1": {"lines": [10001, 10007]}} and said["about"].startswith("The Bengali is the book's own text.") and said["languages"]["bn"]["parts"]["1"]["text"]
    joined = []
    monkeypatch.setattr(sample, "_joined", lambda files, into: joined.append((files, into)))
    assert sample.main(SECOND) == 0
    [(files, into)] = joined
    assert into == stones.folder / "sample.m4a" and all(file.parent.parent.parts[-2:] == ("hungry_stones", "night-01") and book_of(int(file.stem)).key == KEY for file in files)


def test_cards_that_are_made_anew_take_only_the_sounds_of_their_own_book_away(stones, tmp_path):
    """Both books have a Night One, and a card's sound says only its number."""
    sounds = {book.key: book.kept_in(tmp_path, "sound", 1) / "en" / "card-1-front.m4a" for book in (FIRST, stones)}
    for sound in sounds.values():
        sound.parent.mkdir(parents=True)
        sound.write_bytes(b"said")

    class TheSecond:
        def in_the_making(self, number):
            return OneNight(number, stones.folder, stones.kept_in(tmp_path, "sound", number), 1, WORDS)

    run = Command(Namespace(night=1, more=False, again=True), {}, never_called, TheSecond(), tmp_path, None)
    run._keep([Card(10001, 10002, {"en": "Who went?"}, {"en": "The way"}, [])])
    assert sounds["shyamchi_aai"].exists() and not sounds["hungry_stones"].exists() and cards_file(1, stones.folder).exists()


def test_every_language_of_the_table_is_one_that_the_app_knows():
    assert all({book.original, *book.into} <= set(LANGUAGES) and book.original not in book.into for book in BOOKS.values())
    assert FIRST.at_once == 14 and BOOKS[KEY].into == ("en", "kn", "hi")
