"""Whether words say where somebody is to be found outside of this app: a web address, a mail, a telephone number, in whichever way a person types them. Code alone, before any model is asked
(`guard.py`). Years, dates, hours and sums of money are none of these, nor is a full stop that has no space behind it.
"""

import re
import unicodedata

from book.names import LETTERS
from server.names import UNSEEN

A_LETTER = f"(?:(?!_)[{LETTERS}])"
NO_LETTER_BEFORE, NO_LETTER_AFTER = rf"(?<![{LETTERS}])", rf"(?![{LETTERS}])"


def _one_of(*words):
    return "(?:" + "|".join(unicodedata.normalize("NFKC", word) for word in words) + ")"


# A web address

DOT = _one_of("dot", "ಡಾಟ್", "डॉट", "डाट", "डौट")
NEVER_A_WORD = _one_of("com", "org", "ಕಾಮ್", "ಕಾಂ", "ಆರ್ಗ್", "कॉम", "कौम", "ऑर्ग")  # how an address ends that no sentence begins with, whatever stands around its point
ALSO_A_WORD = _one_of("net", "info", "biz", "co", "io", "ly", "gl", "gg", "tv", "app", "dev", "xyz", "site", "online", "shop", "store", "club", "live", "link", "page", "blog", "chat", "edu", "gov", "uk", "in", "me")
IN_AN_INDIAN_SCRIPT = _one_of("ನೆಟ್", "ಇನ್", "ಕೋ", "ಭಾರತ", "नेट", "इन", "भारत")  # not "को": "उस डॉट को देखो"
GOES_ON = _one_of("the", "a", "an", "her", "his", "my", "our", "your", "their", "its", "this", "that", "each", "every", "one", "between", "front")  # "a dot in the middle"
ADDRESSES = [
    re.compile(pattern)
    for pattern in (
        rf"(?i)://|{NO_LETTER_BEFORE}(?:https?|www){NO_LETTER_AFTER}",
        rf"(?i){A_LETTER}\s*[\[({{]?\s*(?:\.|{NO_LETTER_BEFORE}{DOT})\s*[\])}}]?\s*{NEVER_A_WORD}{NO_LETTER_AFTER}",
        rf"{A_LETTER}\.(?:{ALSO_A_WORD}|{ALSO_A_WORD.upper()}|{IN_AN_INDIAN_SCRIPT}){NO_LETTER_AFTER}",  # with a capital it is the next sentence: "She came home.In the evening"
        rf"(?i)[\[({{]\s*(?:\.|{DOT})\s*[\])}}]\s*(?:{ALSO_A_WORD}|{IN_AN_INDIAN_SCRIPT}){NO_LETTER_AFTER}",
        rf"(?i){NO_LETTER_BEFORE}{DOT}\s+(?:{ALSO_A_WORD}|{IN_AN_INDIAN_SCRIPT}){NO_LETTER_AFTER}(?!\s+{GOES_ON}{NO_LETTER_AFTER})",
        rf"(?i){A_LETTER}\.[a-z]{{2,}}/\w",
    )
]
LETTER_BY_LETTER = re.compile(r"(?<!\S)\S(?: \S){3,}(?!\S)")

# A mail, or a name by which somebody is found elsewhere

PROVIDERS = _one_of("g-?mail", "hotmail", "yahoo", "outlook", "rediff(?:mail)?", "icloud", "proton(?:mail)?", "ಜಿ-?ಮೇಲ್", "ಯಾಹೂ", "जी-?मेल", "याहू", "हॉटमेल", "आउटलुक", "रेडिफ़?(?:मेल)?")
MAILS = [
    re.compile(pattern, re.IGNORECASE)
    for pattern in (
        rf"@{A_LETTER}|{A_LETTER}@\S",
        r"[\[({]\s*at\s*[\])}]",
        rf"{NO_LETTER_BEFORE}(?:at|ಅಟ್|एट|ऐट|अट)\s+{PROVIDERS}{NO_LETTER_AFTER}",
    )
]

# A telephone number

# In Hindi "छह" has four spellings, and people use the English words too.
IN_HINDI = {
    0: ("शून्य", "सिफ़र", "सिफर", "ज़ीरो", "जीरो"), 1: ("एक", "वन"), 2: ("दो", "टू"), 3: ("तीन", "थ्री"), 4: ("चार", "फ़ोर", "फोर"), 5: ("पाँच", "पांच", "फ़ाइव", "फाइव"), 6: ("छह", "छः", "छ:", "छे", "छै", "सिक्स"),
    7: ("सात", "सेवन"), 8: ("आठ", "एट"), 9: ("नौ", "नाइन"),
}  # fmt: skip
# Typed in Latin letters some of these are English words ("do", "teen", "sat"): they are a number only where so many of them stand in a row and nothing else does.
TYPED_IN_LATIN = "ek|do|teen|tin|cha+r|pa+n?ch|chh?a?h|chh?e|sa+t|a+th|nau|no|zero|shoo?nya|sifar"
DIGITS = {
    0: ("zero", "oh", "ಸೊನ್ನೆ", "ಶೂನ್ಯ", "ಜೀರೋ", "ಝೀರೋ", "sonne"), 1: ("one", "ಒಂದು", "ಒನ್", "ondu"), 2: ("two", "ಎರಡು", "ಟು", "ಟೂ", "eradu"), 3: ("three", "ಮೂರು", "ತ್ರೀ", "mooru", "muru"),
    4: ("four", "ನಾಲ್ಕು", "ಫೋರ್", "naalku", "nalku"), 5: ("five", "ಐದು", "ಫೈವ್", "aidu"), 6: ("six", "ಆರು", "ಸಿಕ್ಸ್", "aaru", "aru"), 7: ("seven", "ಏಳು", "ಸೆವೆನ್", "ಸೆವನ್", "elu", "yelu"),
    8: ("eight", "ಎಂಟು", "ಏಟ್", "ಎಯ್ಟ್", "ಎಯಿಟ್", "entu"), 9: ("nine", "ಒಂಬತ್ತು", "ಒಂಭತ್ತು", "ನೈನ್", "ombattu", "ombhattu"),
}  # fmt: skip
WORTH = {unicodedata.normalize("NFKC", word): str(digit) for digits in (DIGITS, IN_HINDI) for digit, words in digits.items() for word in words}
TIMES = {"double": 2, "ಡಬಲ್": 2, "triple": 3, "ಟ್ರಿಪಲ್": 3, "डबल": 2, "ट्रिपल": 3}
A_DIGIT_WORD = re.compile(rf"{NO_LETTER_BEFORE}(?:({_one_of(*TIMES)})[\s-]+)?({_one_of(*sorted(WORTH, key=len, reverse=True))}|[0-9]){NO_LETTER_AFTER}")
BETWEEN = rf"(?:[^{LETTERS}]|_)"
A_RUN = re.compile(rf"[0-9](?:{BETWEEN}{{0,3}}[0-9])*")  # in plain digits: `_plain` has made them so
A_DATE = re.compile(r"(?<!\d)(?:(?:0?[1-9]|[12]\d|3[01])([-/.])(?:0?[1-9]|1[0-2])\1(?:1[5-9]|20)\d\d|(?:1[5-9]|20)\d\d-(?:0[1-9]|1[0-2])-(?:0[1-9]|[12]\d|3[01]))(?!\d)")
SPACED_DATE = re.compile(r"(?:0?[1-9]|[12]\d|3[01]) (?:0?[1-9]|1[0-2]) (?:1[5-9]|20)\d\d")
YEARS = re.compile(r"(?:1[5-9]|20)\d\d(?:\D+(?:1[5-9]|20)\d\d)+")
A_SUM = re.compile(r"\d{1,3}(?:,\d{2,3})*,\d{3}")
OF_A_TELEPHONE, OF_A_LONG_ONE = 7, 10  # digits: the fewest of a number inside a town; a number that can be called from everywhere
A_ROW_OF_HINDI = re.compile(rf"(?i){NO_LETTER_BEFORE}(?:(?:{TYPED_IN_LATIN}){NO_LETTER_AFTER}{BETWEEN}{{0,3}}){{{OF_A_TELEPHONE + 1},}}")
IN_SO_MANY = 3  # parts: seven figures that stand each alone are being counted, and are no number of a town


def says_where(text):
    """Whether an address, a mail or a telephone number stands there."""
    plain = _plain(text)
    joined = LETTER_BY_LETTER.sub(lambda found: found[0].replace(" ", ""), plain)
    if any(pattern.search(words) for words in (plain, joined) for pattern in ADDRESSES + MAILS):
        return True
    return A_ROW_OF_HINDI.search(plain) is not None or any(_is_a_telephone(run[0]) for run in A_RUN.finditer(A_DIGIT_WORD.sub(_in_digits, plain.casefold())))


def _plain(text):
    """The same words in plain letters and plain digits, whichever script or shape they were typed in, without what nobody sees."""
    kept = (letter for letter in unicodedata.normalize("NFKC", text).replace("\u3002", ".") if letter not in UNSEEN and unicodedata.category(letter) not in ("Cf", "Me"))
    return "".join(str(digit) if (digit := unicodedata.digit(letter, None)) is not None else letter for letter in kept)


def _in_digits(found):
    times, digit = found.groups()
    return WORTH.get(digit, digit) * TIMES.get(times, 1)


def _is_a_telephone(run):
    """`run`: digits, with a few signs between them."""
    left = A_DATE.sub(" ", run).strip()
    digits, parts = re.sub(r"\D", "", left), re.findall(r"\d+", left)
    if len(digits) < OF_A_TELEPHONE or SPACED_DATE.fullmatch(left) or YEARS.fullmatch(left):
        return False
    if A_SUM.fullmatch(left) and len(digits) < OF_A_LONG_ONE:
        return False
    return len(digits) > OF_A_TELEPHONE or len(parts) <= IN_SO_MANY
