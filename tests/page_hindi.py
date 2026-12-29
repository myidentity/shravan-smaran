"""Hindi in the stand-in servers: `server.speaks("hi")` offers it on every page and lets it in everywhere, and gives every text of the tests that has a language a Hindi one too. The tests of the screens say
a text in English and in Kannada; what stands here in `HINDI` is its Hindi, and any other is its Kannada in Devanagari letters (`made_hindi.py`), which has the script and the length of one."""

import os
import re
import sys
import unicodedata

from tests.made_hindi import in_devanagari

LANGUAGES = ("en", "kn", "hi")
_LATIN, _KANNADA, _DEVANAGARI = "A-Za-z", "\u0c80-\u0cff", "\u0900-\u0963\u0966-\u097f"  # the danda is of all three Indian ones
FOREIGN = {"en": re.compile(f"[{_KANNADA}{_DEVANAGARI}]"), "kn": re.compile(f"[{_LATIN}{_DEVANAGARI}]"), "hi": re.compile(f"[{_LATIN}{_KANNADA}]")}  # on a screen in this language
OWN_NAMES = ("English", "ಕನ್ನಡ", "हिन्दी")  # each stands on its press in every language
PLACES = ("languages", "clubs", "talks", "evenings")  # what the server writes into the first tag of a page (`server/offered.py`)
OF_PICTURES = tuple(os.environ.get("PICTURES_IN", "en,kn").split(","))  # of which languages a photograph is taken of every screen
HINDI = {
    "The Savitri vow was about to begin.": "सावित्री व्रत शुरू होने वाला था।",
    "My mother was ill with malaria.": "मेरी माँ को मलेरिया था।",
    "Malaria had been clinging to her constantly.": "मलेरिया उसका पीछा ही नहीं छोड़ रहा था।",
    "In this vow, one must make 108 rounds of the banyan tree for three days.": "इस व्रत में तीन दिन तक बरगद की 108 परिक्रमाएँ करनी होती हैं।",
    "If my mother walked even a little, she would get dizzy.": "माँ थोड़ा भी चलती, तो उसे चक्कर आने लगते।",
    "My mother called out, “Shyam”.": "माँ ने पुकारा, “श्याम”।",
    "I went to my mother and asked, “What is it, mother?”": "मैंने माँ के पास जाकर पूछा, “क्या है, माँ?”",
    "Then what happened to your elder sister Akka’s wedding?": "फिर तुम्हारी बड़ी बहन अक्का की शादी का क्या हुआ?",
    "Ram asked.": "राम ने पूछा।",
    "Well then, listen, after much wandering around, a match was found at last.": "तो सुनो, बहुत भटकने के बाद आख़िर एक रिश्ता तय हुआ।",
    "We all had to go from Palgad to Ratnagiri.": "हम सबको पालगड से रत्नागिरी जाना था।",
    "I must have been six or seven years old then.": "मैं तब छह-सात साल का रहा होऊँगा।",
    "Fifty to seventy-five people from the village and our household set out.": "गाँव और घर के पचास-पचहत्तर लोग निकले।",
    "The bullock carts reached Harnai port.": "बैलगाड़ियाँ हर्णै बंदरगाह पहुँचीं।",
    "What does Bayo mean?": "बयो का मतलब क्या है?",
    "Bayo is a fond name. At her parents’ home people called Shyam’s mother that, because everybody loved her.": "बयो प्यार का नाम है। मायके में सब लोग श्याम की माँ को प्यार से यही कहते थे।",
    "Bayo is a fond name for a girl. In Shyam’s mother’s house everybody called her that when she was small.": "बयो किसी लड़की को प्यार से पुकारने का नाम है। श्याम की माँ छोटी थीं, तब घर में सब उन्हें यही कहते थे।",
    "Does Shyam’s mother get well?": "क्या श्याम की माँ ठीक हो जाती है?",
    "We haven’t come to that yet. Shall we read on, and find out together?": "कहानी अभी वहाँ तक नहीं पहुँची है। आगे सुनें, और साथ-साथ जानें?",
    "What is his mother ill with?": "उसकी माँ को क्या बीमारी है?",
    "She has malaria, and it keeps coming back.": "उसे मलेरिया है, और वह बार-बार लौट आता है।",
    "What did Shyam’s mother say one should be ashamed of?": "श्याम की माँ ने क्या कहा, शर्म किस बात की करनी चाहिए?",
    "Shame is for doing wrong": "शर्म ग़लत काम की",
    "Shyam was too shy to walk round the banyan tree.": "श्याम को बरगद की परिक्रमा करने में शर्म आ रही थी।",
    "Shyam’s mother said God’s work brings no shame.": "श्याम की माँ ने कहा, भगवान के काम में कैसी शर्म।",
    "She told him to be ashamed of doing wrong.": "उसने कहा, शर्म ग़लत काम करने में करो।",
    "Why could Shyam’s mother not walk round the tree herself?": "श्याम की माँ ख़ुद परिक्रमा क्यों नहीं कर पाई?",
    "Too weak to walk": "चलने की ताक़त नहीं",
    "She was ill with malaria.": "उसे मलेरिया था।",
    "What made Shyam say, “I will go”?": "श्याम ने “मैं जाता हूँ” क्यों कहा?",
    "Shyam goes after all": "आख़िर श्याम गया",
    "He saw that his mother was sad.": "उसने देखा कि माँ उदास है।",
    "He did not want her to walk.": "वह नहीं चाहता था कि माँ चले।",
    "I cannot be angry with you, dear Shyam!": "मैं तुम पर ग़ुस्सा नहीं हो सकती, मेरे श्याम!",
}  # fmt: skip
HINDI = {english: unicodedata.normalize("NFC", said) for english, said in HINDI.items()}


def _said(english, kannada):
    """The Hindi of what stands in a table in these two languages, whatever it is nested in."""
    if isinstance(kannada, str):
        return HINDI.get(english) or in_devanagari(kannada)
    if isinstance(kannada, list | tuple):
        return type(kannada)(_said(one, other) for one, other in zip(english if len(english) == len(kannada) else kannada, kannada, strict=True))
    if isinstance(kannada, dict):
        return {key: _said(english.get(key), value) for key, value in kannada.items()}
    return kannada


def _too(told, seen):
    """Every table {"en": ..., "kn": ...} in it gets its Hindi, in its place: whoever holds the table has it then."""
    if id(told) in seen or not isinstance(told, dict | list | tuple):
        return
    seen.add(id(told))
    if isinstance(told, dict) and {"en", "kn"} <= set(told) and "hi" not in told:
        told["hi"] = _said(told["en"], told["kn"])
    for one in told.values() if isinstance(told, dict) else told:
        _too(one, seen)


def hindi_too(told):
    """The same, of what a test has read from a file of the book."""
    _too(told, set())
    return told


def in_hindi_too():
    seen = set()
    for name, module in list(sys.modules.items()):
        if name.startswith(("tests.page_", "tests.test_page_", "tests.phone", "__main__")):
            for told in list(vars(module).values()):
                _too(told, seen)


def foreign(said, code, *own):
    """The letters of another language in what is said on a screen, but for the presses of the languages and for `own`: what stands there as somebody said or wrote it."""
    for one in (*own, *OWN_NAMES):
        said = said.replace(one, "")
    return FOREIGN[code].findall(said)


def first_tag(languages, let_in):
    """The first tag of a page as the server writes it, for these languages; `let_in`: those that may go to the clubs, into a talk and to the open evening."""
    return '<html lang="en"' + "".join(f' data-{place}="{",".join(languages if place == "languages" else let_in)}"' for place in PLACES) + ">"
