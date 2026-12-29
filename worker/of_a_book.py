"""What is one book's own in what the models are told, and in what code looks for in their answers: who says "I" in its lines, how that one is to be called, and by which words an answer
shows that Svaram took the story for its own. The first book's words are the measured ones, and stay to the letter.
"""

import re
from dataclasses import dataclass

from book.books import FIRST
from book.hindi import BEGINS, ENDS, freely
from worker.whose_mother import HINDI, KANNADA, WORDS

# The first book: Shyam tells it, and says "my mother".

ONCE_MORE = (
    'You wrote "{said}". Nobody in the book is your own mother, nor the listener\'s: she is Shyam\'s mother. Write the same '
    "answer once more, in {language}, and call her Shyam's mother. Write only the answer."
)

# The second: two people say "I", one after the other, and the book gives neither a name. No model may give them one, nor take the side of one of them.

ONCE_MORE_OF_TWO = (
    'You wrote "{said}". Whoever says "I" in the book is neither you nor the listener. Write the same answer once more, in {language}, and say '
    '"the traveller" of the one, and "the stranger" of the other whom he meets in the train. Write only the answer.'
)
HAPPENED = "was|were|had|lived|stayed|slept|sat|heard|saw|turned|smiled|laughed|left|joined|entered|took|came|went|felt|said|told|met|worked|collected|began|got|stood"
THEIRS = {
    "en": "kins(?:man|men)|relatives?|cousins?|companions?|servants?|clerk|palace|house|residence|office|job|post|work|chair|horse|chest|room"
    "|cook|carriage|cart|hat|report|hall|salary|dinner|father|breast|body|shoulders?",  # these are the second part's
    "kn": "ಸಂಬಂಧಿ|ಬಂಧು|ಸೇವಕ|ಗುಮಾಸ್ತ|ಅರಮನೆ|ಮನೆ|ಕಚೇರಿ|ಕೆಲಸ|ಕುರ್ಚಿ|ಕುದುರೆ|ಎದೆ|ಕೋಣೆ|ಅಡುಗೆಯವ|ಗಾಡಿ|ಹ್ಯಾಟ್|ವರದಿ|ಸಭಾಂಗಣ|ಸಂಬಳ|ಊಟ|ದೇಹ|ಹೆಗಲ",
    "hi": "रिश्तेदार|संबंधी|साथी|नौकर|सेवक|मुंशी|क्लर्क|किरानी|महल|घर|मकान|दफ़्तर|कार्यालय|नौकरी|काम(?! (?:आ|की ))|कुर्सी|घोड़ा|घोड़े|छाती|सीना|सीने|कमरा|कमरे"
    "|रसोइया|रसोइये|रसोइए|बावर्ची|गाड़ी|ताँगा|ताँगे|टोपी|टोप|हैट|बग्घी|टमटम|रिपोर्ट|हॉल|तनख़्वाह|वेतन|खाना|खाने|भोजन|पिता|शरीर|बदन|कंधा|कंधे|कंधों",
}
HAPPENED_THERE = f"{HAPPENED}|drove|called|ordered|reached|startled|burst|became"
# In Kannada what somebody did ends in ದೆ or ತೆ after "I". "It is", "it does", "with", "again" and "story" end so too.
DID = r"(?:(?<!ಇ)(?<!ತ್ತ)ದೆ|(?<!್)(?<!ಜೊ)(?<!ಕ)(?<!ವಿ)ತೆ)(?:ನು|ವು)?"
# In Hindi "मैंने" is always followed by what somebody did. After "मैं" it is one of these, and of nobody else who comes in between ("मैं नहीं जानती कि वह कहाँ गया"); after "मुझे" what befell one.
WENT = (
    "(?:था|थी|थे|थीं|गया|गयी|गई|गए|गये|आया|आयी|आई|आए|आये|बैठा|बैठी|बैठे|सोया|सोई|सोए|लौटा|लौटी|लौटे|उठा|उठी|उठे|हँसा|हँसी|हँसे|हँस पड़ा|पड़ा|पड़ी|पड़े|पहुँचा|पहुँची|पहुँचे|चला|चली|चले|निकला|निकली|निकले|लगा|लगी|लगे|रुका|रुकी|रुके"
    "|मिला|मिली|मिले|ठहरा|ठहरी|ठहरे|भागा|भागी|भागे|गिरा|गिरी|गिरे|डरा|डरी|डरे|मुड़ा|मुड़ी|मुड़े|मुस्कुराया|मुस्कुराई|मुस्कराया|चौंका|चौंकी|जीता|जीते|जीती|हारा|हारे|हारी|खेला|खेले|खेली)"
)
NOBODY_ELSE = f"(?:(?!{BEGINS}(?:कि|जो|वह|वे|उस|उसे|उसने|उन्हें|उन्होंने|{freely('जहाँ|कहाँ')}|कब|क्यों|कैसे|कौन|क्या){ENDS})[^.?!।,])*?"
I_DID = rf"{BEGINS}(?:{freely('मैंने|हमने')}{ENDS}|(?:{freely('मैं')}|हम)\s{NOBODY_ELSE}{BEGINS}{freely(WENT)}{ENDS})"
IT_BEFELL_ME = rf"{BEGINS}(?:मुझे|मुझको|{freely('हमें')}|हमको)\s{NOBODY_ELSE}{BEGINS}(?:{freely(WENT)}|दिया|दी|दिए|हुआ|हुई|हुए){ENDS}"
MINE_OR_YOURS = "मेरा|मेरे|मेरी|हमारा|हमारे|हमारी|तेरा|तेरे|तेरी|तुम्हारा|तुम्हारे|तुम्हारी|आपका|आपके|आपकी"


def _of_mine_in_hindi(theirs):
    """Whatever of theirs is called mine or yours, with at most one word in between that says how it is."""
    return rf"{BEGINS}(?:{MINE_OR_YOURS})\s+(?:[{HINDI}]+[ाेी]\s+)?(?:{freely(theirs)}){ENDS}"


THEIR_WORDS = {
    "en": re.compile(rf"\b(?:my|your|our)\s+(?:\w+\s+)?(?:{THEIRS['en']})\b|\b(?:I|we)\s+(?:\w+ly\s+|never\s+)?(?:(?:did|could)(?:\s+not|n['’]t)\s+\w+|{HAPPENED_THERE})\b", re.IGNORECASE),
    "kn": re.compile(
        rf"(?<![{KANNADA}])(?:(?:ನನ್ನ|ನಮ್ಮ|ನಿಮ್ಮ|ನಿನ್ನ)\s+(?:[{KANNADA}]+\s+)?(?:{THEIRS['kn']})|ನಾ(?:ನು|ವು)\s[^.?!।]*?{DID}(?![{KANNADA}])|(?:ನನಗೆ|ನಮಗೆ)\s[^.?!।]*?(?:ಲಿಲ್ಲ|ಯಿತು|ತ್ತು)(?![{KANNADA}]))"
    ),
    "hi": re.compile(f"{_of_mine_in_hindi(THEIRS['hi'])}|{I_DID}|{IT_BEFELL_ME}"),
}

# The third: a storyteller tells it and never says "I"; whoever speaks in it does, between quotation marks.

ONCE_MORE_OF_THE_CHIEF = (
    'You wrote "{said}". Nobody in the book is your own, nor the listener\'s. Write the same answer once more, in {language}, and name whom you mean: '
    "Deyi, the Ballala, the minister, Deyi's daughter, Koti, Chennaya, Sayina Baidya. Write only the answer."
)
OF_THE_CHIEFS_COUNTRY = {  # the second row of each: what the second milestone brings
    "en": "daughter|husband|wife|mother|brother|sister|sons?|children|twins|minister|chief|bearers|servants|palanquin|foot|womb"
    "|uncle|ball|ox|oxen|fields?|Kambula|seeds?|coconuts?|astrologer|house|homes?|hands?",
    "kn": "ಮಗಳು|ಗಂಡ|ಹೆಂಡತಿ|ತಾಯಿ|ಅಣ್ಣ|ತಂಗಿ|ಮಕ್ಕಳು|ಮಂತ್ರಿ|ನಾಯಕ|ಅಧಿಕಾರಿ|ಆಳುಗಳು|ದಂಡಿಗೆ|ಪಾದ|ಕಾಲು"
    "|ಮಾವ|ಚೆಂಡ|ಎತ್ತ|ಗದ್ದೆ|ಕಂಬುಳ|ಬೀಜ|ತೆಂಗಿನ|ಜೋಯಿಸ|ಮನೆ|ಕೈ",
    "hi": "बेटी|बेटियाँ|पति|पत्नी|माँ|माता|भाई|भाइयों|बहन|बहनें|बेटा|बेटे|बेटों|बच्चा|बच्चे|बच्चों|जुड़वाँ|मंत्री|सरदार|मुखिया|नायक|अधिकारी|कहार|कहारों|नौकर|नौकरों|सेवक|सेवकों|पालकी|डोली|पैर|पैरों|पाँव|कोख|गर्भ"
    "|मामा|चाचा|गेंद|बैल|बैलों|खेत|खेतों|कंबुला|कंबुळा|कंबळ|बीज|नारियल|ज्योतिषी|घर|हाथ|हाथों",
}
THEY_DID = f"healed|won|lost|played|ploughed|sowed|sent|beat|{HAPPENED}"
THE_CHIEFS_WORDS = {
    "en": re.compile(rf"\b(?:my|your|our)\s+(?:\w+\s+)?(?:{OF_THE_CHIEFS_COUNTRY['en']})\b|\b(?:I|we)\s+(?:\w+ly\s+|never\s+)?(?:(?:did|could)(?:\s+not|n['’]t)\s+\w+|{THEY_DID})\b", re.IGNORECASE),
    "kn": re.compile(rf"(?<![{KANNADA}])(?:(?:ನನ್ನ|ನಮ್ಮ|ನಿಮ್ಮ|ನಿನ್ನ)\s+(?:[{KANNADA}]+\s+)?(?:{OF_THE_CHIEFS_COUNTRY['kn']})|ನಾ(?:ನು|ವು)\s[^.?!।]*?{DID}(?![{KANNADA}]))"),
    "hi": re.compile(f"{_of_mine_in_hindi(OF_THE_CHIEFS_COUNTRY['hi'])}|{I_DID}"),
}
IN_QUOTES = re.compile(r"“[^”]*”|\"[^\"]*\"|‘[^’]*’(?!\w)")  # what somebody in the book says, in their own words


@dataclass(frozen=True)
class OfABook:
    people: str  # how a model that answers is to speak of them
    once_more: str  # what it is told when it took them for its own
    on_cards: str  # and how a card is to speak of them
    ours: dict  # {language: the words by which it does}
    rests_on: str = ""  # which lines a card may rest on, {lines}: for a book in which few are short enough to stand on one
    says_quotes: bool = False  # whether the words between quotation marks may be theirs
    says_i: tuple = ()  # ((a line, {language: who says "I" from there on}), ...), in a book where not everywhere the same one does
    # How the model that checks is asked whether a sentence adds something: 'Does "..." {adds}?'
    adds: str = "add a wish, a fear, a reason, a deed or words that no line tells, or give one person's to another"


OF = {
    "shyamchi_aai": OfABook(
        people="""\
The people of the story belong to the story: name them ("Shyam's mother"). Never say "your mother" or "my mother"
of somebody in the book.""",
        once_more=ONCE_MORE,
        on_cards="""\
"I" in the lines is Shyam: write "Shyam" and "Shyam's mother", never "I", "you", "my mother" or "your mother". No advice,
no praise, nothing about the reader.""",
        ours=WORDS,
    ),
    "hungry_stones": OfABook(
        people="""\
The people of the story belong to the story. Two of them say "I" in the lines, one after the other, and the book names neither:
say "the traveller" of the first, and "the stranger" of the second, whom he meets in the train. Never give either a name. Never say "I", "my", "you" or "your"
of somebody in the book. Never say whether what the stranger tells is true, nor which of them is right about it.""",
        once_more=ONCE_MORE_OF_TWO,
        on_cards="""\
Two people say "I" in the lines, one after the other, and the book names neither: write "the traveller" for the first and "the
stranger" for the second, whom he meets in the train, never "I" or "you", and never a name for either. The lines are only the beginning of a story: say
nothing of what may come of it, nor whether what the stranger tells is true. What he only hears, or what only seems so to him, a card says so: "he hears", "it seems to him", and never that it was so.
No advice, no praise, nothing about the reader.""",
        ours=THEIR_WORDS,
        rests_on="""\
Few lines of this author are short enough to stand on a card. So each of your cards rests on one of the lines that follow, each on another one: it asks for
what that line tells, and answers from it and from the lines around it. Copy its number whole, all its figures. Take those of which there is something to tell,
and a turn of the story before a feeling: what happens to him, what he does, what a place is like. The points tell it plainly, one thing each: "The boy hears a knock."
"He opens the door, and nobody is there."
{lines}

Each title is a small sentence that says who does what: "The boy hides a key".""",
        says_quotes=True,
        says_i=((10001, {"en": "The traveller", "kn": "ಪ್ರಯಾಣಿಕ", "hi": "यात्री"}), (10020, {"en": "The stranger", "kn": "ಅಪರಿಚಿತ", "hi": "अजनबी"})),
        adds="say something that no line tells, or say of one person what the lines tell of another",
    ),
    "koti_chennaya": OfABook(
        people="""\
The people of the story belong to the story: name them ("Deyi", "the Ballala", "the minister"). Never say "I", "my", "you" or "your" of somebody in the book. The Ballala is
the chief, and Perumalu is his name. Speak of everybody with respect, as the story's own country does: tell what the minister shouted only when it is asked for, and
in the book's words.""",
        once_more=ONCE_MORE_OF_THE_CHIEF,
        on_cards="""\
Nobody in the lines is the reader or you: name them ("Deyi", "the Ballala"), never "I", "you", "my" or "your". The lines are only the beginning of a story: say nothing of what may come of it.
Make no card of what the minister shouts at Deyi, nor of who she is by birth, nor of anybody's death, nor of a spell. A point is a plain sentence that
a line tells, about somebody who is named in it: "The bearers carried the palanquin."; never "the lines" or "the story". No advice, no praise, nothing about the reader.""",
        ours=THE_CHIEFS_WORDS,
        rests_on="""\
Each of your cards rests on one of the lines that follow, each on another one, for only these are short enough to stand on a card: it asks for what that line tells, and answers from it and
from the lines around it. Copy its number whole, all its figures. Take those of which there is something to tell, and leave a bare cry or question.
{lines}

Ask what somebody did or said, or how; ask why only where a line gives the reason. Two points, or three, and no more, each of at most 80 letters and about one thing. Each title is a small sentence of at most 28 letters
that says who does what: "The boy hides a key". Say "the brothers", "the minister", "the chief" there: a name is long.""",
        says_quotes=True,
        adds="say something that no line tells, or say of one person what the lines tell of another",  # with the first book's words the check threw out what the lines say word for word
    ),
}


def of(book):
    """What is this book's own. `book`: a `book.books.Book`."""
    return OF[book.key]


def as_told(book, lines, row=lambda number, words: words, language="en"):
    """The lines, which are in this language, as a model is given them, each written by `row`; before each stands who says it, in a book where not everywhere the same one says "I". Measured on
    ten true and ten untrue sentences about the second book: of the true ones the check let 4 stand where each was named once and it was asked as of the first book, and 10 with his name before every
    line and this book's `adds`; of the untrue ones none either way."""

    def said(number, words):
        who = next((one for first, one in reversed(of(book).says_i) if number >= first), None)
        return f"{who.get(language, who['en'])}: {words}" if who else words

    return "\n".join(row(number, said(number, words)) for number, words in lines.items())


def takes_for_ours(text, language, book=FIRST):
    """The words by which an answer makes somebody of this book Svaram itself, or the listener's own, or None."""
    own = of(book)
    found = own.ours[language].search(IN_QUOTES.sub(" ", text) if own.says_quotes else text)
    return found[0] if found else None


def from_english(words, book=FIRST):
    """Of the words file's `svaram` what whoever puts an answer about this book into the language is given: some of the book's words, and examples. Another book has its own
    under its number: no file of the page names one."""
    given = words["from_english"]
    return given if book.key == FIRST.key else given["of_other_books"][str(book.number)]
