"""The pictures of a night's part: a table beside its texts that says at which line each comes, the same for every language."""

import json
from pathlib import Path

import pytest

from book.night import PARTS
from book.pictures import load_pictures, pictures_file
from book.reading import Night
from book.sarvam import Plain
from tests.made_night import FIRST, LAST, PART
from tests.made_pictures import COLOURS, IN, pictures_in, table_for

THE_BOOK = Night()
SETTLED = """252 01 | 256 02 | 258 03 | 260 02 | 276 03 | 282 04 | 299 05 | 304 02 | 310 06 | 318 07 | 320 02 | 325 08 | 329 01 | 335 09 | 347 10 | 351 01"""
SETTLED_PLATES = """252 01 | 256 02 | 258 03 | 282 04 | 299 05 | 310 06 | 318 07 | 325 08 | 347 10"""
WORKER = Path(__file__).parent.parent / "worker"


def rows(text):
    return {int(row.split()[0]): row.split()[1] for row in text.split("|")}


def written(where, **changes):
    """The table of lines 4 to 13 with these changes, in a file."""
    path = where / "pictures.json"
    path.write_text(json.dumps({**table_for(FIRST, LAST), **changes}), encoding="utf-8")
    return path


def test_the_books_own_table_is_the_one_that_was_settled():
    pictures = THE_BOOK.pictures()
    assert pictures.folder == "night-01"
    assert pictures.by_ear == rows(SETTLED) and list(pictures.by_ear) == sorted(pictures.by_ear)
    assert pictures.plates == rows(SETTLED_PLATES) and list(pictures.plates) == sorted(pictures.plates)


def test_the_first_picture_comes_with_the_parts_first_line():
    assert min(THE_BOOK.pictures().by_ear) == THE_BOOK.first


def test_every_picture_of_the_books_table_is_there():
    if not (THE_BOOK.folder / "pictures").exists():
        pytest.skip("they are not drawn yet")
    for name in set(THE_BOOK.pictures().by_ear.values()):
        assert THE_BOOK.picture("night-01", name) is not None, name


def test_a_table_is_read_as_it_is_written(tmp_path):
    pictures = load_pictures(written(tmp_path), FIRST, LAST)
    assert (pictures.folder, pictures.by_ear) == (IN, {4: "01", 6: "02", 8: "03", 9: "02", 11: "04"})
    assert pictures.plates == {4: "01", 6: "02", 8: "03", 11: "04"}


def test_a_part_without_the_file_has_no_pictures_and_that_is_no_fault(tmp_path):
    pictures = load_pictures(tmp_path / "none.json", FIRST, LAST)
    assert (pictures.by_ear, pictures.plates) == ({}, {})
    first_part = Night(part=1)
    assert not pictures_file(1).exists() and PARTS[1][0] == first_part.first
    assert first_part.pictures().by_ear == {}


@pytest.mark.parametrize(
    ("changes", "says"),
    [
        ({"by_ear": [[3, "01"]], "plates": []}, "3 is no line of the part"),
        ({"by_ear": [[4, "01"], [14, "02"]], "plates": []}, "14 is no line of the part"),
        ({"by_ear": [["4", "01"]], "plates": []}, "'4' is no line of the part"),
        ({"by_ear": [[True, "01"]], "plates": []}, "True is no line of the part"),
        ({"by_ear": [[4, "01"], [8, "02"], [6, "03"]], "plates": []}, "6 comes after 8"),
        ({"by_ear": [[4, "01"], [4, "02"]], "plates": []}, "4 comes after 4"),
        ({"plates": [[6, "02"], [4, "01"]]}, "4 comes after 6"),
        ({"plates": [[5, "01"]]}, "no row of by_ear"),
        ({"plates": [[4, "02"]]}, "no row of by_ear"),
        ({"plates": [[6, "02"], [9, "02"]]}, "02 is twice among the plates"),
        ({"by_ear": [[4, "1"]], "plates": []}, "'1' is not two digits"),
        ({"by_ear": [[4, "001"]], "plates": []}, "'001' is not two digits"),
        ({"by_ear": [[4, "0a"]], "plates": []}, "'0a' is not two digits"),
        ({"by_ear": [[4, "01\n"]], "plates": []}, "is not two digits"),
        ({"by_ear": [[4, "೦೧"]], "plates": []}, "is not two digits"),
        ({"by_ear": [[4, 10]], "plates": []}, "10 is not two digits"),
        ({"folder": "../source"}, "'../source' is no name of a folder"),
    ],
)
def test_a_table_that_is_not_so_is_refused_in_a_plain_sentence(tmp_path, changes, says):
    with pytest.raises(Plain) as refusal:
        load_pictures(written(tmp_path, **changes), FIRST, LAST)
    assert says in str(refusal.value) and "pictures.json" in str(refusal.value)


def test_a_picture_is_found_by_its_folder_and_its_name_and_nothing_else_is(tmp_path):
    pictures_in(tmp_path, PART, FIRST, LAST)
    night = Night(folder=tmp_path, part=PART)
    for name in COLOURS:
        assert night.picture(IN, name) == tmp_path / "pictures" / IN / f"{name}.webp"
    (tmp_path / "pictures" / "01.webp").write_bytes(b"beside the folders")
    (tmp_path / "pictures" / IN / "cover.webp").write_bytes(b"no picture of a moment")
    for folder, name in ((IN, "05"), ("none", "01"), (IN, "cover"), ("..", "01"), (".", "01"), ("", "01"), (f"{IN}/../{IN}", "01"), (IN, "01\n")):
        assert night.picture(folder, name) is None, (folder, name)


def test_no_model_is_told_of_the_pictures():
    """What a model is given is built under `worker/`, and nothing there knows that there are any."""
    files = [path for path in WORKER.rglob("*") if path.is_file() and "__pycache__" not in path.parts]
    assert len(files) > 20
    assert [str(path) for path in files if "picture" in path.read_text(encoding="utf-8").lower()] == []
