"""The lines of Night One of the first book that were put right by hand, as its second-read files name them; and the book's folder with those lines taken back."""

from book.books import FIRST
from book.night import lines_in, second_read_file, write_lines

LANGUAGES = ("en", "kn")


def by_hand(language):
    """{the line's number: (as it was, as it is)} of those that no model of Sarvam's wrote."""
    rows = [row.split("\t") for row in second_read_file(language).read_text(encoding="utf-8").splitlines()[1:]]
    return {int(number): (was, now) for number, was, now, *by in rows if by and by[0].startswith("hand")}


def as_it_was(language):
    """{number: line} of the whole night, with those lines as Sarvam's model had left them."""
    return lines_in(language) | {number: was for number, (was, _) in by_hand(language).items()}


def the_folder_as_it_was(folder):
    """A folder like the book's own, with the same files, but for those lines."""
    folder.mkdir()
    for path in FIRST.folder.iterdir():
        (folder / path.name).symlink_to(path)
    for language in LANGUAGES:
        file = folder / f"night-01.{language}.tsv"
        file.unlink()
        write_lines(file, as_it_was(language))
    return folder
