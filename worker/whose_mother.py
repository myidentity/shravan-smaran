"""The lines are told by Shyam, who says "my mother", and the model that writes the answers carries his words over although
it is told not to. A listener who hears "your mother is ill" is frightened. So code looks at every finished answer.
"""

import re

KANNADA = "\u0c80-\u0cff"
# Mine, yours or ours; then at most one word more, which is nobody's name; then any usual word for a mother.
WORDS = {
    "en": re.compile(
        r"\b(?:my|your|our)\s+(?:\w+\s+)?(?:mother|mommy|mummy|mom|mum|mama|mamma|ma|amma|aai|ayi)\b(?!\s+(?:tongue|land)\b)", re.IGNORECASE
    ),
    "kn": re.compile(
        rf"(?<![{KANNADA}])(?:ನನ್ನ|ನಮ್ಮ|ನಿಮ್ಮ|ನಿನ್ನ)(?:ಮ್ಮ|ವ್ವ|\s+(?:[{KANNADA}]+(?<![ನರ])\s+)?(?:ತಾಯಿ(?!ನುಡಿ|ನಾಡ|ಭಾಷೆ)|ಅಮ್ಮ|ಅವ್ವ|ಅಬ್ಬೆ|ಮಾತೆ|ಆಯಿ(?!ತ)))"
    ),
}


def calls_her_ours(text, language):
    """The words by which an answer makes somebody's mother Svaram's own or the listener's, or None."""
    found = WORDS[language].search(text)
    return found[0] if found else None
