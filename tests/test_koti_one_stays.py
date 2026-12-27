"""Nothing of the third book's first milestone changed when the second came: its lines in both languages, its times, its cards, who speaks and who is who, its pictures, and the pages it was cut from,
byte for byte. What is the whole book's gained rows and lost none: `test_koti_pages.py`, `test_koti_names.py`, `test_koti_two_voices.py`."""

import hashlib

from book.books import BOOKS

FOLDER = BOOKS["koti_chennaya"].folder
AS_THEY_WERE = "3fb515ad84df7b9267e794b6305d35df7faf51e3d4a8ee9ddae4e7b357367db1"  # of the name and the SHA-256 of each file


def files_of_the_first():
    typed = [f"source/typed/{name}.wikitext" for name in (*range(10, 15), "title")]
    pages = [f"source/page_{number:03d}.json" for number in range(1, 6)]
    return sorted([*typed, *pages, *(str(path.relative_to(FOLDER)) for path in (*FOLDER.glob("night-01.*"), *(FOLDER / "pictures" / "night-01").iterdir()))])


def test_every_file_of_the_first_milestone_is_what_it_was():
    files = files_of_the_first()
    said = "".join(f"{name} {hashlib.sha256((FOLDER / name).read_bytes()).hexdigest()}\n" for name in files)
    assert len(files) == 46 and hashlib.sha256(said.encode("utf-8")).hexdigest() == AS_THEY_WERE
