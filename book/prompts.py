"""What the translating model is told. Kept apart from the code that sends it, so that it can be read on its own.

What it is told of the first book and of its Marathi stands here, that of the second in `book/prompts_stones.py`, that of the third
in `book/prompts_koti.py`: `TOLD` puts each beside its book.
"""

from dataclasses import dataclass, field

from book import prompts_koti, prompts_stones
from book.books import FIRST
from book.languages import LANGUAGES

THE_STORY = (
    "The book is Shyamchi Aai ('Shyam's Mother') by Sane Guruji, written in Marathi in 1933. "
    "In the evenings Shyam, a young man, tells his friends in an ashram about his childhood and his mother. "
    "He speaks of his father as Bhau."
)

# Of a night whose lines do not say it plainly enough for every language: who is who, and what is what. It is told as part of the story, in English and
# without a word of any other language: a list of words leaks into the lines.
OF_THE_NIGHT = {
    2: " Here he tells how, as a boy of six or seven, he went with his whole family to the wedding of Akka, his elder sister: by bullock cart to "
    "the shore, then in a rowing boat out to the steamer, a big ship. The aunt in these lines is his father's sister, so she and his mother "
    "are sisters-in-law. She and his mother each have a baby who still drinks at the breast."
}

MARATHI_TO_MIND = (
    "Marathi often leaves out who does a thing: work out from the lines around it who speaks to whom, and about whom. "
    "It speaks of ONE respected person, such as the father, in the plural: that is 'he', never 'they'. "
    "A question whose verb ends in -ू or -ऊ asks 'shall I ...?'. "
    "हो, रे, ग, अग, अरे, नि are small words of tenderness or address: हो inside or at the end of a sentence is never "
    "'yes'. They are left out, or become 'dear' where that is natural. "
    "Such a 'dear' is what a mother says to her child, never a lover's word; where the language has no plain word for "
    "it, leave it out. "
    "म्हणाली, म्हणाला, म्हटले, विचारले on a line of their own only say who has just spoken."
)

# For the English only, and only the words that stand in the lines asked for. Given to another language, such a list
# leaks into its lines.
WORDS_FOR_ENGLISH = {
    "व्रत": "vow (a vow to a god, kept with fasting and worship)",
    "प्रदक्षिणा": "a round, going round (walking round something holy)",
    "पारावर": "the stone platform round the foot of a big tree",
    "पदर पसरला": "spread out the end of her sari, begging",
    "पदरात घे": "take me under your care (literally: into the end of your sari)",
    "पदर लावला": "put the end of her sari to",
    "तपकीर": "snuff",
    "शेतसारा": "land tax",
    "शेतसा-या": "land tax",
    "प-ह्या": "a stream in a gully",
    "अवस": "the night of no moon",
    "तिन्हीसांजा": "dusk",
    "कोस": "kos (about two miles)",
    "गडी": "the servant, a farm hand",
    "कांडपिणी": "the women who pound the grain",
    "माहेर": "her parents' house",
    "सासर": "her husband's house",
    "कुंकू": "kunku (the red mark of a wife whose husband lives)",
    "चुडे": "the bangles of a wife whose husband lives",
    "मेले रोज": "मेले is 'wretched' here, a scolding word, not 'dead'",
    "मेली ती": "मेली is 'wretched' here, a scolding word, not 'dead'",
    "तोटा": "lack, want",
    "ल्यायला": "to wear",
    "देवघेव": "the lending and borrowing, the money dealings",
    "चार धंदे": "a few jobs more",
    "कोंबडयाला": "at cockcrow",
    "वस्तीला": "to stay the night",
    "दूध काढतात, तो": "by milking time",
    "उतार": "a place to wade across",
    "काव": "red ochre, smeared on the body",
    "मान चिरा": "to cut the throat",
    "सल्लेजोडी": "a pair of fine shawls",
    "निर्वाणीचा": "in the last extremity",
    "करूणा येऊ दे": "have pity",
    "काय होते?": "what is the matter? (asked of somebody who is ill)",
    "चालतील": "will do, will count",
    "मोठा झाला": "became great",
    "आणता झाला": "brought (an old form)",
    # and in the lines of Night Two
    "अक्का": "Akka, Shyam's elder sister; whoever hears this line has not heard of her: say 'your elder sister Akka'",
    "लग्नाचे": "of the wedding (the day itself, so not 'marriage')",
    "मुद्दयाशी गाठ": "goes straight to the point; रामची आपली is 'Ram, as always', and no 'you and I'",
    "जमले एकदाचे": "a match was found at last; the wedding itself came later",
    "लग्न रत्नागिरीस": "लग्न is the wedding",
    "पाऊणशे": "seventy-five",
    "धक्का": "a jetty, where a ship can lie",
    "बोटीची फार वाईट स्थिती": "going by steamer was very hard",
    "बोटीजवळ": "to the steamer",
    "बोट दूर": "बोट is the steamer",
    "बोट बंदरात": "बोट is the steamer",
    "पडाव": "a rowing boat that takes people from the shore out to the steamer, which cannot come close",
    "उभे असत": "there were several of them: the rowing boats stood",
    "पडाव लागतो": "gets seasick",
    "पडाव लागावयास": "for the rowing boat to lie alongside the steamer",
    "तांडेल": "the boatman who leads the crew",
    "खलाशी": "the sailors",
    "देखाचा": "the view",
    "ओव्या": "ovis, the verses that women make and sing at their work",
    "ओवी": "an ovi, a verse that women sing at their work",
    "अभंगाचा": "of an abhang, a song of the saints",
    "अभंग, ओव्या": "abhangs, the songs of the saints, and ovis",
    "दुहेरी": "twice over",
    "चंद्र काढिला": "they drove out the Moon: King Chandrasen is meant, whose name begins with the moon",
    "बाहेर काढला, असे ही ओवी": "drove him out, so this ovi tells",
    "माना सारख्या": "सारख्या is 'again and again' here, not 'like'",
    "येथे खडक आहेत": "this is what the light tells the ships, without a word: 'There are rocks here'",
    "तो गलबतास": "तो is 'it', the light, and no man",
    "जितके पाठान्तर": "they know more by heart than we educated people do",
    "सुशिक्षितांस इंग्रजी": "the educated know: 'they', not 'we'",
    "त्यांची वचने": "the verses of the English poets: those the educated people know by heart",
    "माडाची": "of the coconut palm",
    "भवसागरातील": "in the ocean of worldly life",
    "साधका": "those who seek God",
    "असावा, समुद्राला": "असावा and यावी paint a picture: 'when the moon is in the sky and ...'",
    "प्रेमाची भरती": "the high tide of love",
    "आपल्या गोजिरवाण्या": "of its own lovely child: the sea's",
    "हो समुद्रमंथनाच्या": "हो is 'yes' here, the answer to a question; the churning of the ocean is an old story",
    "आपल्या मुलाच्या अंगाखांद्यावर": "on its own child, the sea's, not ours: for the moon to wear",
    "परभारे": "by himself, before Shyam could answer",
    "उलटी येते": "vomits",
    "तो उसळतो": "he flares up in anger",
    "जोरसे": "harder! (a call to pull harder at the oars)",
    "खेचाखेच": "a crush, people packed close together",
    "चुबुक चुबुक": "lapping",
    "अंगावरच्या मुलाला": "the child who was still at her breast",
    "अंगावर पिणारे": "still at the breast",
    "वरचे दूध": "other milk, not a mother's",
    "वरच्या दुधाने": "with other milk, not a mother's",
    "बाळाला बाळसे": "makes the baby round and healthy",
    "आत्या": "my aunt, my father's sister",
    "चावतोस काय असा": "why do you bite so?",
    "राहीना": "would not be quieted",
    "मेल्यासारखे": "as if they could die of shame",
    "झालं काय काटर्याला": "what has the brat got to cry about?",
    "वास्तविक": "in truth",
    "अत्यंत वाण": "the greatest want of it",
    "दीनको दयालू": "a verse in Hindi: there is no other giver so kind to the poor",
    "च्यावच्याव": "chattering",
    "तमासगीर": "people who only look on, as at a show",
    "ती आत्याला": "she said to my aunt",
    "वन्सं": "a wife's respectful word for her husband's sister: 'sister' when she speaks to her, 'her sister-in-law' when it is told",
    "गडयाजवळ": "to the servant",
    "हसू खेळू लागला": "began to laugh and to play",
    "आईच्या अंगावर प्याला": "drank at my mother's breast",
    "मुलासही रडवी": "would let even her own child cry (she does not make him cry)",
    "परमधन्यता": "a deep feeling of being blessed",
    "एकादे वेळेस": "now and then",
    "जवळ असेल ते": "whatever one has, not what lies near",
    "कोणीही कोडकौतुक करील": "anybody will make much of his own child; he alone is great who does so for another's child too, and with as much love",
}


# Whom one says तू, तुम or आप to, and of whom one speaks with respect: Marathi and English do not say it as Hindi must.
HINDI = (
    " In Hindi Shyam speaks of his mother, and of his aunt, with respect (थीं, उन्होंने, उनका). He calls her माँ and says तुम to her. "
    "She says तू to him, never तुम, and calls him बेटा where a word of tenderness is wanted. What he says has a man's or a boy's verbs, what she says a woman's. "
    "Take the words that people use today, not the Marathi ones. A statement ends with ।, a question with ?, a cry with !."
)

NOT_PLAIN = "A line that is not one plain, whole sentence is wrong: say it anew as a storyteller would.\n"


@dataclass(frozen=True)
class Told:
    """What the model is told of one book."""

    story: str
    of_the_night: dict  # {night: more of it}
    to_mind: str  # in the language it was written in
    words: dict  # for the English: {a word of the lines: what it means there}
    not_plain: str  # of a line that somebody doubts
    in_language: dict = field(default_factory=dict)  # {a language it is put into: what is told for that one alone}


TOLD = {
    FIRST.key: Told(THE_STORY, OF_THE_NIGHT, MARATHI_TO_MIND, WORDS_FOR_ENGLISH, NOT_PLAIN, {"hi": HINDI}),
    "hungry_stones": Told(
        prompts_stones.THE_STORY, prompts_stones.OF_THE_NIGHT, prompts_stones.BENGALI_TO_MIND, prompts_stones.WORDS_FOR_ENGLISH, prompts_stones.NOT_PLAIN,
        in_language={"hi": prompts_stones.FOR_HINDI},
    ),  # fmt: skip
    "koti_chennaya": Told(
        prompts_koti.THE_STORY, prompts_koti.OF_THE_NIGHT, prompts_koti.KANNADA_TO_MIND, prompts_koti.WORDS_FOR_ENGLISH, prompts_koti.NOT_PLAIN, prompts_koti.IN_LANGUAGE
    ),
}


def _of(book):
    """(what is told of a book, what its language is called)."""
    return TOLD[book.key], LANGUAGES[book.original].name


def _words(marathi_lines, language, book):
    here = [f"{word} = {meaning}" for word, meaning in TOLD[book.key].words.items() if word in marathi_lines]
    return f"\nWhat some of the words mean here: {'; '.join(here)}." if here and language == "en" else ""


def _names(names, language, book):
    if not names:
        return ""
    listed = ", ".join(f"{name.spelled[book.original]} = {name.spelled[language]}" for name in names)
    return f"\nWrite these names exactly so (an ending may follow): {listed}."


def _refusals(faults):
    if not faults:
        return ""
    listed = "\n".join(f"line {number}: {fault}" for number, fault in faults.items())
    return f"\n\nYour last answer for these lines was refused:\n{listed}"


def row_form(numbers):
    if len(numbers) == 1:
        return f"Answer with exactly one row and nothing else. It begins with `{numbers[0]}<tab>`."
    return (
        f"Answer with exactly {len(numbers)} rows and nothing else, one for each number, each on a line of its own. "
        f"The first begins with `{numbers[0]}<tab>`, the last with `{numbers[-1]}<tab>`."
    )


def translate_task(language, numbers, names, marathi_rows, from_english, night=1, book=FIRST):
    tongue, (told, original) = LANGUAGES[language], _of(book)
    given = f"You are given each line in {original} and in a careful English translation: use both. " if from_english else ""
    return (
        f"You translate a book from {original} into {tongue.name}. {told.story}{told.of_the_night.get(night, '')}\n"
        f"The translation will be read aloud to listeners who know no {original}. {given}"
        f"Say what the {original} line says: all of it, nothing more, nothing milder. Say it as a good storyteller would "
        f"in simple, natural {tongue.name}: what is meant, not word for word. "
        f"{told.to_mind}{told.in_language.get(language, '')}\n"
        "Every row is a number, a tab and one line. Each line keeps its own number: never move words from one line to "
        "another, never join or split lines, even when a line is a single word.\n"
        f"Write every word in the {tongue.script_name} script, names too."
        f"{_words(marathi_rows, language, book)}{_names(names, language, book)}\n{row_form(numbers)}"
    )


def _around(lines, original):
    return [f"The {original} around these lines, only so that you understand; give no row for it:\n{lines}"] if lines else []


def translate_request(marathi_rows, english_rows, around, faults, book=FIRST):
    _, original = _of(book)
    parts = _around(around, original)
    parts.append(f"{original}:\n{marathi_rows}")
    if english_rows:
        parts.append(f"English:\n{english_rows}")
    return "\n\n".join(parts) + _refusals(faults)


DOUBTED = (
    "These lines are doubted: a reader thinks that they do not say what the {original} says, or that nobody would understand them "
    "at first hearing. Weigh every word of the "
    "{original}, above all each 'not' and each command, and whether it is I, we, he or they who does it, before you decide. "
)


def second_read_task(language, names, marathi_rows, doubted=False, night=1, book=FIRST):
    tongue, (told, original) = LANGUAGES[language], _of(book)
    return (
        f"You check a {tongue.name} translation of a {original} book, line by line, against the {original}. {told.story}{told.of_the_night.get(night, '')} "
        f"{told.to_mind}{told.in_language.get(language, '')}\n"
        f"Every row is a number, a tab and one line. For each number ask: does the translation say what the {original} "
        f"line of the SAME number says? A line is wrong if it says something the {original} does not, leaves out something "
        "it says, says the opposite, takes a word for another word, has the wrong person speaking or spoken to, the "
        f"wrong gender or number, belongs to another number, or holds words that are not {tongue.name}.\n"
        "A line that is right stays as it is, even if you would word it differently: do not polish, and do not make it "
        "more literal.\n"
        f"{DOUBTED.format(original=original) + told.not_plain if doubted else ''}"
        "Answer with one row for each WRONG line only: its number, a tab, and the whole line put right in "
        f"{tongue.name}. If no line is wrong, answer with the single word OK. No explanations.\n"
        f"Write every word in the {tongue.script_name} script, names too.{_words(marathi_rows, language, book)}{_names(names, language, book)}"
    )


def second_read_request(marathi_rows, english_rows, text_rows, language, around, faults, book=FIRST):
    _, original = _of(book)
    parts = [*_around(around, original), f"{original}:\n{marathi_rows}"]
    if english_rows:
        parts.append(f"English:\n{english_rows}")
    parts.append(f"The {LANGUAGES[language].name} to check:\n{text_rows}")
    return "\n\n".join(parts) + _refusals(faults)
