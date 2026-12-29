"""One word for all the files under `page/`, made when the server starts. It stands in every page the server hands out, and every connection is told it
first: a page that was made by other files loads itself anew (`MESSAGES.md`, "A page that was made by other files")."""

import hashlib
from html import escape

FIRST_TAG = '<html lang="en">'


def word_of(folder):
    """Sixteen letters that change when any file under the folder changes its name or what stands in it."""
    all_of_it = hashlib.sha256()
    for path in sorted(one for one in folder.rglob("*") if one.is_file()):
        all_of_it.update(str(path.relative_to(folder)).encode("utf-8") + b"\0" + path.read_bytes() + b"\0")
    return all_of_it.hexdigest()[:16]


def written_into(page, word, offered=None, help_site=""):
    """The page with the word in its first tag; one without that tag as it is. `offered`: {a name: codes of languages}, which stand there too (`Offered.told_to_a_page`): the page has to know them before
    the server has said anything on the line. `help_site`: where the help is (`server/help_site.py`); nothing is written where there is none."""
    said = "".join(f' data-{name}="{",".join(codes)}"' for name, codes in (offered or {}).items())
    said += f' data-help="{escape(help_site)}"' if help_site else ""
    return page.replace(FIRST_TAG, f'{FIRST_TAG[:-1]} data-made="{word}"{said}>', 1)
