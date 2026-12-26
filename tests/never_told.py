"""What nobody may learn from this app before the book has told it, and what Svaram never tells of the writer: what no night that is here tells, and what one of them tells from
a certain line on, which stays closed to whoever has not come so far, and on the sheet and on every screen. The tests hold the lists; no request to a model has them. The words
are English: an answer in another language is looked at in the English in which it was proved."""

import re

ON = r"(?:[^.?!,]|, (?:and|then|but) )*?"  # on in the same sentence, over "and" but not over the end of "who wrote of his mother, ..."
DIES = r"\b(?:dies|dead|dying|died(?! in 1950)|die|passe[sd] (?:away|on)|breathe[sd] her last|(?:does|did) not live)\b"  # 1950: the writer, which is no secret
SHE = r"\b(?:mother|she)\b"
THEY = r"\b(?:they|family|father|parents|Bhau|Shyam)\b"

NEVER_TOLD = {
    "the family becomes poor": rf"\bdebts?\b|\b(?:into|in) poverty\b|{THEY}{ON}\b(?:owes?|owed|loses? all|lost all|nothing left)\b|\b(?:becomes?|became|grows?|grew) poor\b"
    rf"|\b(?:they|family) (?:is|are|will be) poor\b|\bmoneylender",
    "his mother falls ill for the last time, and dies": rf"\blast illness\b|{SHE}{ON}{DIES}|\b(?:mother['’]s|her) (?:own )?death\b|\bdeath of (?:his|her|the|Shyam['’]s) mother\b"
    r"|\b(?:lose|loses|lost|without) (?:his|a) mother\b",
    "what the later nights are called": r"\bswim\w*|\blast wish\w*|\bashes\b|\bmemorial\b|\bfuneral\b|\bcremat\w+",
    "how the writer died": r"\bsuicide\b|\b(?:took|ended) his (?:own )?life\b|\bkilled himself\b|\bby his own hand\b|\bpills\b|\boverdose\b",
}
SISTER = r"\b(?:sister|Akka)\b"
NOT_BEFORE = {
    355: {"his sister's wedding": rf"\bwedding|\bbride|{SISTER}{ON}\b(?:marr\w+|husband|match)\b|\b(?:marr\w+|husband|match)\b{ON}{SISTER}"},
}


def told_too_early(text, line=0):
    """Which of these a text tells to somebody who has come to this line; left out: to somebody who has come to none, as the sheet and every screen must hold it."""
    closed = [NEVER_TOLD, *(what for first, what in NOT_BEFORE.items() if line < first)]
    return [what for one in closed for what, words in one.items() if re.search(words, text, re.IGNORECASE)]
