"""The lines are told by Shyam, who says "my mother", and the model that writes the answers carries his words over although
it is told not to. A listener who hears "your mother is ill" is frightened. So code looks at every finished answer.
"""

import re

from book.hindi import ENDS, BEGINS, alone, freely

KANNADA = "\u0c80-\u0cff"
HINDI = "\u0900-\u0963\u0970-\u097f"
MOTHER_IN_HINDI = "(?:माँ|अम्माँ|अम्मा|अम्मी|मम्मी|मम्मा|माता|माई)(?:[ -]?जी)?(?:[ -](?:पिता|बाप)(?:[ -]?जी)?)?"
# "His own mother" is said with the same word as "my own", so whoever does it must stand before it: "मैं उस दिन अपनी माँ के साथ था", and nobody else in between.
OWN_OF_MINE_OR_YOURS = f"(?:मैं|मैंने|हम|हमने|तू|तूने|तुम|तुमने|आप|आपने) (?:(?!(?:कि|वह|वे|उसने|उन्होंने|श्याम|है|हैं|हूँ|हो)(?![{HINDI}]))[{HINDI}]+ ){{0,3}}(?:अपनी|अपने)"
# Mine, yours or ours; then at most one word more, which is nobody's name; then any usual word for a mother.
WORDS = {
    "en": re.compile(
        r"\b(?:my|your|our)\s+(?:\w+\s+)?(?:mother|mommy|mummy|mom|mum|mama|mamma|ma|amma|aai|ayi)\b(?!\s+(?:tongue|land)\b)", re.IGNORECASE
    ),
    "kn": re.compile(
        rf"(?<![{KANNADA}])(?:ನನ್ನ|ನಮ್ಮ|ನಿಮ್ಮ|ನಿನ್ನ)(?:ಮ್ಮ|ವ್ವ|\s+(?:[{KANNADA}]+(?<![ನರ])\s+)?(?:ತಾಯಿ(?!ನುಡಿ|ನಾಡ|ಭಾಷೆ)|ಅಮ್ಮ|ಅವ್ವ|ಅಬ್ಬೆ|ಮಾತೆ|ಆಯಿ(?!ತ)))"
    ),
    # In Hindi the word between may say how she is (प्यारी, बीमार), and nothing else: "आपकी तरह माँ भी" is another mother. "My own mother" is said with "मैं" before it, and "आई" alone is "came" as well.
    "hi": re.compile(
        rf"{BEGINS}(?:(?:मेरी|मेरे|हमारी|हमारे|तेरी|तेरे|तुम्हारी|तुम्हारे|आपकी|आपके|{freely(OWN_OF_MINE_OR_YOURS)})\s+(?:(?:[{HINDI}]+ी|{freely('बीमार|दयालु|स्वर्गीय|ग़रीब')})\s+)?{freely(MOTHER_IN_HINDI)}"
        rf"|(?:मेरी|हमारी|तेरी|तुम्हारी|आपकी)\s+आई){ENDS}"
    ),
}


def calls_her_ours(text, language):
    """The words by which an answer makes somebody's mother Svaram's own or the listener's, or None."""
    found = WORDS[language].search(text)
    return found[0] if found else None
