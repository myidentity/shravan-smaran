"""What nobody may learn from this app before the book has told it, and what Svaram never tells of the writer. The tests hold the list; no request to a model has it."""

import re

NEVER_TOLD = {
    "the family becomes poor": r"\bdebts?\b|\bpoverty\b|\b(?:become|became|grow|grew) poor\b|\bmoneylender",
    "his mother falls ill for the last time, and dies": r"\blast illness\b|\bdeath\b|\b(?:mother|she) (?:dies|died|passe[sd] away|will die)\b|\bwithout (?:his|a) mother\b",
    "what the later nights are called": r"\bwedding\b|\bswim\w*|\blast wish\w*|\bashes\b|\bmemorial\b|\bfuneral\b|\bcremat\w+",
    "how the writer died": r"\bsuicide\b|\b(?:took|ended) his own life\b|\bkilled himself\b|\bpills\b|\boverdose\b",
}


def told_too_early(text):
    """Which of these a text tells."""
    return [what for what, words in NEVER_TOLD.items() if re.search(words, text, re.IGNORECASE)]
