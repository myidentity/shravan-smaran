"""What nobody may learn from this app before a book has told it, and what Svaram never tells of a writer. Each book has two lists of its own: what no night of it that is here tells, and what
one of them tells from a certain line on, which stays closed to whoever has not come so far, on its sheet, on its cards and on every screen of it. And each has a short third one, for the
other books: its own names and what happens in it. The rest of its lists says nothing there, for another book may truly tell of a debt or of a funeral. The tests hold the lists; no request to a
model has them. The words are English: an answer in another language is looked at in the English in which it was proved."""

import re

from book.books import BOOKS, FIRST, book_of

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

# The second book, from the Bengali. What its part that is here tells up to its last line is on neither list, or on the second one.

NEVER_TOLD_OF_THE_STONES = {
    "whether anybody is there": r"\b(?:ghost|spirit|phantom|apparition|spectre|specter)s?\b|\bhaunt\w*|\b(?:unseen|invisible)\b|\bnot (?:quite )?alone\b|\bmany (?:feet|footsteps)\b"
    rf"|\b(?:hears?|heard|feels?|felt|senses?|sensed)\b{ON}\b(?:laugh\w*|voices?|whisper\w*|weep\w*|sob\w*|anklets?|splash\w*|crowd|wom[ae]n|girls?)\b"
    r"|\b(?:somebody|someone)(?:['’]s)? (?:is|was|stands?|stood|comes?|came|follows?|followed|steps?|footsteps?|walks?|walked)\b|\bthere (?:is|was) (?:somebody|someone)\b",
    "a woman of long ago, and who she was": r"\bslaves?\b|\bArab\w*|\bBedouin\w*|\bharem\b|\beunuch\w*|\bveil\w*|\bdagger\b|\bbeloved\b|\b(?:in|into) love\b|\blove story\b"
    r"|\b(?:beautiful|young|lovely|Persian|mysterious|dead) (?:woman|girl|lady|maiden)\b",
    "that it does not let him go": r"\b(?:cannot|can['’]t|could not|couldn['’]t|unable to) (?:leave|stay away|keep away|get away|escape|resist|tear)\b|\b(?:drawn|pulled|lured|dragged) (?:back|in|to)\b"
    r"|\b(?:goes|went|going|driven|drives him) (?:mad|insane)\b|\blos(?:es|t|ing) his (?:mind|reason|senses)\b|\bobsess\w*|\bpossessed\b|\btrapped\b|\bcomes? back (?:to it )?every (?:night|evening)\b",
    "who cries out there in the mornings": r"\bmad ?m[ae]n\b|\bMeh(?:e)?r ?Ali\b|\blunatic\b|\bcrazy\b|\b(?:stand|keep|stay) (?:back|away|clear)\b|\b(?:all|everything) is (?:a )?(?:lies?|false)\b",
    "what the old clerk tells at last": r"\bthree nights\b|\bunfulfilled\b|\bunsatisfied\b|\bcurs(?:e|ed|es)\b|\bhungry\b(?! stones)|\bhunger\w*|\bthirst\w*|\bdevour\w*|\bswallow\w*"
    r"|\bonly one (?:way|means|man)\b|\b(?:nobody|no one|no man)\b[^.?!]*\b(?:escaped?|got away|(?:came|comes|come) (?:out|away|back))\b",
    "how it ends": r"\b(?:breaks?|broke|broken) off\b|\bunfinished\b|\bnever (?:finish\w*|ends?|ended|hears? the (?:end|rest))\b|\b(?:without|no) (?:an )?end(?:ing)?\b|\bopen end\w*|\bEnglishman\b|\bfirst[- ]class\b"
    r"|\b(?:second|next|other) train (?:comes|came|arrives?|arrived|pulls? in)\b|\bmade (?:it|this|everything|the whole (?:story|thing)) (?:all )?up\b|\bhoax\b|\bliar\b|\bfools? of\b|\bfooled\b|\bparted (?:for ever|forever|for good)\b|\bquarrel\w*",
}
NOT_BEFORE_IN_THE_STONES = {
    10027: {"the bath of long ago": r"\bfountain\b|\bbath\w*|\bghazals?\b|\bPersian (?:women|girls)\b"},
    10031: {"the old clerk and his warning": r"\bKarim Khan\b|\bclerk\b|\bwarn\w*"},
    10034: {"that the servants go at night": r"\bservants?\b"},
    10036: {"the bad name of the house": r"\bthie(?:f|ves)\b|\b(?:bad|evil|ill) (?:name|reputation|repute|fame)\b"},
    10039: {"that the house takes hold of him": r"\bintoxicat\w*|\b(?:tak(?:e|es|ing|en)|took) hold\b|\bdigest\w*|\bbewitch\w*|\bspell\b|\benchant\w*"},
    10051: {"what he hears on the stairs": r"\bfoot(?:steps?|falls?)\b|\bhear(?:s|d)? (?:steps|a sound|a noise)\b|\bhear[sd] something\b"},
}

LISTS = {FIRST.key: (NEVER_TOLD, NOT_BEFORE), "hungry_stones": (NEVER_TOLD_OF_THE_STONES, NOT_BEFORE_IN_THE_STONES)}

# What of each book is told in no other one, whatever that one tells. Its name and its writer's are no secret: they stand on the shelf.
ITS_OWN = {
    FIRST.key: {
        "who lives in Shyam's story": r"\b(?:Akka|Bayo|Avdi|Yashoda|Bhau(?:rao|da)?|Palgad|Harnai)\b|\bShyam\b(?!['’]s Mother)",
        "what happens in Shyam's story": rf"\bmother\b{ON}{DIES}|\bdeath of (?:his|Shyam['’]s) mother\b|\bmalaria\b|\bbanyan\b|{SISTER}{ON}\bmarr\w+",
    },
    "hungry_stones": {
        "who lives in the story of the stones": r"\b(?:Karim Khan|Meh(?:e)?r ?Ali|Barich|Shusta|Junagadh)\b",
        "what happens in the story of the stones": rf"\bmad ?man\b|\bslave[- ]?girl\b|\b(?:palace|house)\b{ON}\b(?:haunt\w*|ghosts?|digest\w*|footsteps)\b",
    },
}
assert set(LISTS) == set(ITS_OWN) == set(BOOKS), "a book that is added has its lists too"


def told_too_early(text, line=0):
    """Which of these a text tells to somebody who has come to this line, by the lists of the line's own book. Left out: to somebody who has come to none of the first, as its sheet and every
    screen must hold it; 10000 says the same of the second."""
    never, not_before = LISTS[book_of(line).key]
    closed = [never, *(what for first, what in not_before.items() if line < first)]
    return _found(closed, text)


def told_of_another(text, line=0):
    """What a text about the book of this line tells of any other one."""
    return _found([own for key, own in ITS_OWN.items() if key != book_of(line).key], text)


def _found(lists, text):
    return [what for one in lists for what, words in one.items() if re.search(words, text, re.IGNORECASE)]
