"""A remark in which somebody tells of their own life: never put right, whatever the checks make of it. It is seen by code, in the remark's
English, before anything is asked. In doubt it is a memory, for then Svaram is silent.
"""

import re

THE_SPEAKERS = re.compile(r"\b(?:I|me|my|mine|myself|we|us|our|ours|ourselves)\b", re.IGNORECASE)

# "I" and "me" in these only say whose view it is. What is not in this list makes a remark a memory.
VIEWS = (
    r"I(?: (?:just|really|still|also|do|don't|can't|cannot|honestly|personally))* (?:think|believe|say|guess|mean|suppose|bet|reckon|imagine|assume)",
    r"I(?: (?:just|really|do|don't))? (?:find|feel)",
    r"I(?:'d| would|'ll| must| have to) say",
    r"I(?: (?:just|really|do))? (?:like|liked|love|loved|hate|hated) (?:how|that|the way)",
    r"I(?:'m| am)(?: (?:quite|pretty|very|almost))? sure",
    r"if I(?:'m| am) not (?:wrong|mistaken)",
    r"if I remember (?:right|rightly|well|correctly)",
    r"as far as I (?:know|remember|can tell)",
    r"(?:as|the way) I see it",
    r"if you ask me",
    r"in my (?:opinion|view)",
    r"to my mind",
    r"my guess is",
    r"my favou?rite (?:part|bit|line|moment|scene)",
    r"as we(?: (?:just|all))? (?:heard|read|know|were told)",
    r"we all know",
    r"I tell you",
    r"let me tell you",
    r"mark my words",
    r"my (?:god|goodness|gosh|lord|word)",
    r"(?:seems|seemed|sounds|sounded|looks|looked|feels|felt|appears) (?:to|for) me",
)
# These only where a sentence or a part of it begins: "it happened to me", "nobody would believe me" tell of something else.
VIEWS_IN_FRONT = r"(?:^|[.!?,;:])\s*(?:(?:and|but|so|well|yes|no),? )?(?:to me|for me|believe me|trust me)"
A_VIEW = re.compile(rf"\b(?:{'|'.join(VIEWS)})\b|{VIEWS_IN_FRONT}\b", re.IGNORECASE)

QUOTED = re.compile(r'"[^"]*"|“[^”]*”')
# What somebody in the story says, to the end of the sentence, or until the speaker comes in: "she said go, and I went".
WHO_SAYS = r"(?<!\bwhen )(?<!\bif )\b(?:he|she|they|(?:his|her|their) \w+)(?: (?:also|then|just|even|only))?"
SAYS = r"(?:says?|said|asks?|asked|(?:tells?|told|asks?|asked) (?:him|her|them|his \w+|her \w+|their \w+))\b(?!(?: to)? (?:me|us)\b)"
THE_SPEAKER = r"\b(?:and|but|like|as) (?:I|me|my|we|us|our)\b"
SAID_BY_ANOTHER = re.compile(rf"{WHO_SAYS} {SAYS}.*?(?=[.!?;]|$|{THE_SPEAKER})", re.IGNORECASE)


def is_a_memory(english, names):
    """Whether the speaker says "I" or "we" of a story of their own. `names`: those of the book; who names one of them is left to the checks."""
    text = english.replace("’", "'")
    if any(re.search(rf"\b{name}\b", text) for name in names):
        return False
    outside = QUOTED.sub(" ", text)
    own = outside if any(map(str.isalpha, outside)) else text  # a model has put the whole remark in quotation marks
    return THE_SPEAKERS.search(A_VIEW.sub(" ", SAID_BY_ANOTHER.sub(" ", own))) is not None
