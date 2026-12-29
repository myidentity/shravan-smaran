"""A book of the shelf of which nobody is told more than its own row's sentence, its writer, its language and its kind. A model writes why a book suits what somebody asks for, and has the row's moods to go by,
for by them the book is found; but whoever reads this one is to find the rest there herself. So a sentence about it stands only if every word of it is one of these. In doubt it gives way to the row's own,
which suits everybody. Its kind may be named, as she names it when she asks. Every language is looked at as it is shown: a sentence in Kannada or in Hindi never was an English one. In Hindi each
form of a word stands here as a word of its own.
"""

import re
from dataclasses import dataclass

from book.hindi import HINDI, one_spelling
from book.names import JOINERS, LETTERS

WORD = re.compile(rf"[{LETTERS}]+")


@dataclass(frozen=True)
class OnlyThis:
    phrases: re.Pattern  # whose words may stand together, and not each alone
    words: frozenset  # each as it is
    begin: tuple = ()  # how a word may begin, in a language that hangs its endings on


def _words(text):
    return frozenset(text.split())


def _in_hindi(phrases, words):
    """The same where a word has several spellings: `one_spelling`."""
    return OnlyThis(re.compile(one_spelling(phrases)), _words(one_spelling(f"{SMALL_WORDS_IN_HINDI} {words}")))


SMALL_WORDS_IN_HINDI = (
    "यह ये है हैं इस इसे इसमें इसके इसकी इसका में एक और भी की का के को से ने पर जो जिसे जिसमें जैसी जैसा वाली वाला उस उसे आप आपको आपकी आपके आपने चाहते चाहती चाहा माँगी माँगा पूछी पूछा कही कहा पसंद वैसी वैसा ही तो"
    " कहानी कहानियाँ कहानियों कथा किताब पुस्तक पुरानी पुराना पुराने छोटी लिखी लिखा हुई गई गयी लेखक सुनाती कहती बताती बारे"
)

OF = {
    "hungry_stones": {
        "en": OnlyThis(
            re.compile(r"\bghost (?:story|stories|tales?)\b|\bsomething by\b|\bmov(?:es|ing) alone\b|\beverybody else avoids\b|\bgrown-?ups?\b", re.IGNORECASE),
            _words("a an the it its is this that and also so as in into by of for from with to who you your him his he wish wished ask asked asks suits fits matches matching"
                   " book story stories tale tales short old white eerie spooky mystery palace at night tax collector set written wrote writer work works tells rabindranath tagore bengali bangla"),
        ),
        "kn": OnlyThis(
            re.compile("ದೆವ್ವದ ಕ[ಥತ]ೆ(?:ಗಳು|ಯಾಗಿದೆ|ಯಿದು|ಯಿದೆ|ಯನ್ನು)?|ಒಂಟಿಯಾಗಿ ಬರುತ್ತಾನೆ|ಎಲ್ಲರೂ ದೂರವಿಡುವ"),
            _words("ಇದು ಇದೆ ಈ ಒಂದು ಒಬ್ಬ ಮತ್ತು ಅವರ ಅವರು ನೀವು ನಿಮ್ಮ ನಿಮಗೆ ಕೇಳಿದ ಕೇಳಿದಂತೆ ಹಳೆಯ ಹಳೇ ಬಿಳಿ ಬಿಳಿಯ ಸಣ್ಣ ಹೇಳುತ್ತದೆ ಬರೆದ ಬರೆದದ್ದು ಬರೆದರು ಬರೆದಿದ್ದಾರೆ"),
            ("ಕಥೆ", "ಕತೆ", "ಅರಮನೆ", "ಪುಸ್ತಕ", "ಕೃತಿ", "ಇದರ", "ತೆರಿಗೆ", "ಅಧಿಕಾರಿ", "ಬಂಗಾಳಿ", "ರವೀಂದ್ರನಾಥ", "ಟ್ಯಾಗೋರ", "ಟಾಗೋರ"),
        ),
        "hi": _in_hindi(
            "(?:भूत|भूतों|भूत-प्रेत|प्रेत|भूतिया|भुतहा) (?:की |वाली )?(?:कहानी|कहानियाँ|कथा)|अकेला (?=(?:(?:उस|इस|एक|पुराने|सफ़ेद) )*महल में)|जिससे सब कतराते|सब कतराते",
            "सफ़ेद महल रात डरावनी डरावना रहस्य रहस्यमय रहस्यमयी कर अधिकारी आता रवींद्रनाथ ठाकुर टैगोर बांग्ला बंगाली",
        ),
    },
    # An old legend: a model knows how it ends, and that the two brothers are its heroes.
    "koti_chennaya": {
        "en": OnlyThis(
            re.compile(r"\bfolk ?(?:tales?|story|stories)\b|\btreads? on a thorn\b|\bcan heal\b|\bfor (?:all|every) ages?\b|\btwo brothers\b|\bwest coast\b", re.IGNORECASE),
            _words("a an the it its is this that and also so as in into by of for from with to who you your him his he her she wish wished ask asked asks suits fits matches matching about where one alone only"
                   " book story stories tale tales old sung told short chief healer woman women medicine thorn envy knows know tulu country kannada written wrote writer work works tells panje mangesh rao"),
        ),
        "kn": OnlyThis(
            re.compile("ಮುಳ್ಳನ್ನು ತುಳಿ(?:ಯುತ್ತಾನೆ|ದ)|ಗುಣಪಡಿಸಬಲ್ಲ(?:ವಳು)?"),
            _words("ಇದು ಇದೆ ಈ ಒಂದು ಒಬ್ಬ ಒಬ್ಬಳು ಒಬ್ಬಳೇ ಮತ್ತು ಅವರ ಅವರು ಅವನ ಅವನನ್ನು ನೀವು ನಿಮ್ಮ ನಿಮಗೆ ಕೇಳಿದ ಕೇಳಿದಂತೆ ಹಳೆಯ ಹಳೇ ಬಗ್ಗೆ ಹೇಳುತ್ತದೆ ಬರೆದ ಬರೆದದ್ದು ಬರೆದರು ಬರೆದಿದ್ದಾರೆ"),
            ("ಕಥೆ", "ಕತೆ", "ಪುಸ್ತಕ", "ಕೃತಿ", "ಇದರ", "ಜನಪದ", "ಜಾನಪದ", "ಬಲ್ಲಾಳ", "ಮುಳ್ಳ", "ಮದ್ದ", "ಔಷಧ", "ಮಹಿಳೆ", "ಹೆಂಗಸ", "ಅಸೂಯೆ", "ತುಳು", "ಕನ್ನಡ", "ಪಂಜೆ", "ಮಂಗೇಶರಾವ"),
        ),
        "hi": _in_hindi(
            "काँटा चुभता|काँटा चुभ जाता|(?:बस |सिर्फ़ |केवल )?एक (?:ही )?(?:औरत|स्त्री|महिला)|ठीक कर सकती|दो भाइयों|दो भाई|पश्चिमी तट",
            "लोककथा लोककथाओं लोक गाथा गाई जाने मुखिया सरदार वैद्य औरत स्त्री महिला दवा जड़ी बूटी काँटा काँटे ईर्ष्या जलन तुलु प्रदेश कन्नड़ पंजे मंगेश राव हर उम्र",
        ),
    },
}


def tells_too_much(why, book, language):
    """Whether this sentence under a found book says a word more of it than may be said. `book`: its id. Of every other book anything may stand that its row says."""
    only = OF.get(book, {}).get(language)
    if only is None:
        return book in OF
    why = one_spelling(JOINERS.sub("", why)) if language == HINDI else JOINERS.sub("", why)
    rest = WORD.findall(only.phrases.sub(" ", why).casefold())
    return not all(word in only.words or word.startswith(only.begin) for word in rest)
