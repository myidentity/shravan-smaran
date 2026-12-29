"""Whether a sentence in Hindi tells if the one who says "I" in it is a man or a woman: the end of the verb does. Who writes in English or in Kannada has not said it, and nobody is to be told it of them.
Code can see it where "मैं" stands there, and in the endings that nothing but "I" has. A sentence that leaves the "I" out is not seen.
"""

import re

LETTER = "\u0900-\u0963\u0971-\u097f"  # without the full stop and the figures
A_WORD_ENDS = rf"(?![{LETTER}])"
TWICE_THE_SAME = re.compile(rf"([{LETTER}]+)\s*/\s*\1{A_WORD_ENDS}")  # "हूँ/हूँ"
AND_IS = r"\s+(?:हूँ|हूं|था|थी)"
BOTH = re.compile(rf"[{LETTER}]+{AND_IS}\s*/\s*[{LETTER}]+{AND_IS}{A_WORD_ENDS}|[{LETTER}]+\s*/\s*[{LETTER}]+")  # "आऊँगा/आऊँगी", "बैठा था/बैठी थी": both ends stand there, and nothing is told
OF_I_ALONE = re.compile(
    rf"[{LETTER}]*(?:ूँ|ूं|ऊँ|ऊं)(?:गा|गी){A_WORD_ENDS}"  # I shall
    rf"|[{LETTER}]*(?:ता|ती|रहा|रही|गया|गई|गयी|आया|आई|आयी|चुका|चुकी|पाया|पाई|वाला|वाली|हुआ|हुई|थका|थकी|अकेला|अकेली|बड़ा|बड़ी|छोटा|छोटी|बूढ़ा|बूढ़ी|अच्छा|अच्छी|का|की)\s+(?:नहीं\s+)?(?:हूँ|हूं){A_WORD_ENDS}"  # I am
)
A_PART_ENDS = re.compile(rf"[^{LETTER}\w\s\-/]+|\n|(?<![{LETTER}])(?:और|लेकिन|मगर|कि|क्योंकि|इसलिए|(?<!मैं )(?:तो|जब|तब)){A_WORD_ENDS}")
I_DID = re.compile(rf"(?<![{LETTER}])मैं(?=\s)(.*)", re.DOTALL)  # not "मैंने": after that the verb goes with what was done
DID = re.compile(
    rf"(?<![{LETTER}])(?:था|थी|गया|गई|गयी|आया|आई|आयी|हुआ|हुई|रोया|रोई|पाया|पाई|सका|सकी|रहा|रही|चुका|चुकी|लगा|लगी|पड़ा|पड़ी|बैठा|बैठी|उठा|उठी|निकला|निकली|चला|चली|पहुँचा|पहुँची|पहुंचा|पहुंची"
    rf"|भूला|भूली|बोला|बोली|हँसा|हँसी|हंसा|हंसी|सोया|सोई|रुका|रुकी|लौटा|लौटी|डरा|डरी|घूमा|घूमी|समझा|समझी|भागा|भागी|दौड़ा|दौड़ी|जागा|जागी|गिरा|गिरी|मिला|मिली|पला|पली|लाया|लाई){A_WORD_ENDS}"
    rf"|[{LETTER}]+(?:ता|ती)\s*$"  # "मैं नहीं जानती", at its end
)


ALONE, BEFORE_HERE = rf"(?<![{LETTER}/])", rf"(?=\s+(?:नहीं\s+)?(?:हूँ|हूं){A_WORD_ENDS})"  # no other end stands beside it; and before "I am"
ENDS = [
    (re.compile(rf"{ALONE}([{LETTER}]*(?:ूँ|ूं|ऊँ|ऊं))(?:गा|गी){A_WORD_ENDS}(?!\s*/)"), r"\1गा/\1गी"),
    (re.compile(rf"{ALONE}([{LETTER}]+)(?:ता|ती){BEFORE_HERE}"), r"\1ता/\1ती"),
    (re.compile(rf"{ALONE}(?:रहा|रही){BEFORE_HERE}"), "रहा/रही"),
    (re.compile(rf"{ALONE}(?:का|की){BEFORE_HERE}"), "का/की"),
]


def with_both_ends(text):
    """The same with both ends of a verb where nothing but that end tells it: "कल आऊँगा/आऊँगी". What was done ("मैं रोई") stays as it is: there more than one word may tell it."""
    text = TWICE_THE_SAME.sub(r"\1", text)
    for one, both in ENDS:
        text = one.sub(both, text)
    return text


def man_or_woman(text):
    """The words that tell it, or None."""
    text = BOTH.sub(" / ", TWICE_THE_SAME.sub(r"\1", text))
    if found := OF_I_ALONE.search(text):
        return found[0].strip()
    for part in A_PART_ENDS.split(text):
        if (said := I_DID.search(part)) and DID.search(said[1]):
            return said[0].strip()
    return None
