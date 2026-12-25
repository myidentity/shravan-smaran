"""The words by which a text speaks of itself: "I", "my", "we", "our". The book is told by Shyam, who says "I"; Svaram never does when it tells
what the book has."""

import re

KANNADA = "\u0c80-\u0cff"
JOINERS = "\u200c\u200d"  # inside a word: with an ending behind one, "Shyam" looks as if "my" began there
# In Kannada only the beginning of the word, for its ending changes: "I" and "we" with those endings alone that no other word has beside them,
# as "many", "boat" and "boatman" do.
I_KN = "ನನ್ನ|ನನಗ|ನಾನ[\u0cc1\u0cc2\u0cc7\u0cca]|ನಾನಂತ|ನಾನಲ್ಲ|ನಾನಾಗ|ನಾನಿದ್ದ|ನಾನಿನ್ನ|ನಾನಿರ"
WE_KN = "ನಮ್ಮ|ನಮಗ|ನಾವ[\u0cc1\u0cc2\u0cc7]|ನಾವಂತ|ನಾವೆಲ್ಲ|ನಾವಿಬ್ಬ|ನಾವಿದ್ದ|ನಾವಿನ್ನ|ನಾವಿರ"
WORDS = {
    "en": re.compile(r"\b(?:I|me|my|mine|myself|we|us|our|ours|ourselves)\b", re.IGNORECASE),
    "kn": re.compile(rf"(?<![{KANNADA}{JOINERS}])(?:{I_KN}|{WE_KN})[{KANNADA}{JOINERS}]*"),
}


def says_i(text, language):
    """The first such word of a text, or None."""
    found = WORDS[language].search(text)
    return found[0] if found else None
