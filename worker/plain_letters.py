"""English as people write it. Sarvam's ear sometimes puts a capital on every word of a question ("Why a Banyan Tree?"),
and the model that checks it then judges the same question differently (measured).
"""


def plain_letters(text, names):
    """The text without capitals, if every word that could go without one has one; the first word and names keep theirs."""
    words = text.split(" ")
    kept = {part for name in names for part in name.split()}
    others = [place for place, word in enumerate(words) if place and word[:1].isalpha() and not _keeps_its_capital(word, kept)]
    if not any(len(words[place]) > 1 and words[place][0].isupper() for place in others):
        return text
    if any(words[place][0].islower() for place in others if len(words[place].strip("?!.,")) > 1):
        return text
    return " ".join(word.lower() if place in others else word for place, word in enumerate(words))


def _keeps_its_capital(word, names):
    bare = word.strip("?!.,;:\"'").removesuffix("'s").removesuffix("’s")
    return bare in names or bare == "I" or bare.startswith(("I'", "I’"))
