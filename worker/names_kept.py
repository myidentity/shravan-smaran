"""Whether an answer that was put into Hindi carries the names of the book as the book spells them. Two names that belong to one person stand side by side there as they do in English: "Deyi Baiditi" became "Deyi ... from
Baiditi" once, and one woman was two. And a name that has no row in the names file is held by the one below: "Budi" became "old", of a woman.

It looks at every name of the book, reads answers in Hindi and no others, and says nothing to a model: an answer that fails is refused, and the book's own line stands alone.
"""

import re
from functools import lru_cache

from book.books import BOOKS
from book.hindi import side_by_side
from book.names import load_names, names_file

# Words of the books' English lines that are names and have no row in `names.json`, as the Hindi texts have them. A row there would change what is given and looked for in the other languages too.
NO_ROW = {
    "shyamchi_aai": {"Akka": "अक्का", "Mother India": "भारत माता"},
    "hungry_stones": {"Mahmud the Second": "महमूद द्वितीय", "Horatio": "होरेशियो"},
    "koti_chennaya": {"Budi": "बूदी", "Ayana": "अयन", "South Kanara": "दक्षिण कन्नड़"},
}


def a_name_apart(hindi, english, book):
    """The names of the English, one of them or several side by side, that the Hindi has otherwise, as the English writes them; None where each stands as it should."""
    key = book.key
    spelled = _spelled(key)
    for found in _side_by_side(key).finditer(english):
        names = re.findall("|".join(map(re.escape, spelled)), found[0])
        if not re.search(side_by_side([spelled[name] for name in names]), hindi):
            return found[0]
    return None


@lru_cache
def _spelled(key):
    """{a name in English: the same in Hindi}, the longest first."""
    rows = {name.spelled["en"]: name.spelled["hi"] for name in load_names(names_file(BOOKS[key])) if "hi" in name.spelled}
    return dict(sorted((rows | NO_ROW.get(key, {})).items(), key=lambda row: -len(row[0])))


@lru_cache
def _side_by_side(key):
    """Two names or more with nothing between them but a space; or one that has no row, alone."""
    one = f"(?:{'|'.join(map(re.escape, _spelled(key)))})"
    alone = "|".join(map(re.escape, NO_ROW.get(key, {}))) or r"(?!)"
    return re.compile(rf"\b(?:{one}(?: (?:the )?{one})+|{alone})\b")
