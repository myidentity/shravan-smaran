"""What the translating model is told. Kept apart from the code that sends it, so that it can be read on its own."""

from book.languages import LANGUAGES

THE_STORY = (
    "The book is Shyamchi Aai ('Shyam's Mother') by Sane Guruji, written in Marathi in 1933. "
    "In the evenings Shyam, a young man, tells his friends in an ashram about his childhood and his mother. "
    "He speaks of his father as Bhau."
)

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
    "मुद्दयाशी गाठ": "keeps to the point",
    "एकदाचे": "at last",
    "पाऊणशे": "seventy-five",
    "धक्का": "a jetty, where a ship can lie",
    "बोटीची": "of the steamer",
    "बोटीजवळ": "to the steamer",
    "बोट दूर": "बोट is the steamer",
    "बोट बंदरात": "बोट is the steamer",
    "पडाव": "a rowing boat that takes people from the shore out to the steamer, which cannot come close",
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
    "चंद्र काढिला": "they brought out the Moon: King Chandrasen, whose name begins with the moon",
    "माडाची": "of the coconut palm",
    "गलबतास": "to the ships",
    "भवसागरातील": "in the ocean of worldly life",
    "साधका": "those who seek God",
    "वचने": "sayings, verses",
    "प्रेमाची भरती": "the high tide of love",
    "परभारे": "by himself, before Shyam could answer",
    "तो उसळतो": "he flares up in anger",
    "चुबुक चुबुक": "lapping",
    "अंगावरच्या मुलाला": "the child who was still at her breast",
    "अंगावर पिणारे": "still at the breast",
    "वरचे दूध": "other milk, not a mother's",
    "वरच्या दुधाने": "with other milk, not a mother's",
    "आत्या": "my aunt, my father's sister",
    "राहीना": "would not be quieted",
    "मेल्यासारखे": "as if they could die of shame",
    "वास्तविक": "in truth",
    "अत्यंत वाण": "the greatest want of it",
    "दीनको दयालू": "a verse in Hindi: there is no other giver so kind to the poor",
    "काटर्याला": "the brat (a rude word for a child)",
    "च्यावच्याव": "chattering",
    "तमासगीर": "people who only look on, as at a show",
    "वन्सं": "a wife's respectful word for her husband's sister: 'sister' when she speaks to her, 'her sister-in-law' when it is told",
    "गडयाजवळ": "to the servant",
    "एकादे वेळेस": "now and then",
}


def _words(marathi_lines, language):
    here = [f"{word} = {meaning}" for word, meaning in WORDS_FOR_ENGLISH.items() if word in marathi_lines]
    return f"\nWhat some of the words mean here: {'; '.join(here)}." if here and language == "en" else ""


def _names(names, language):
    if not names:
        return ""
    listed = ", ".join(f"{name.spelled['mr']} = {name.spelled[language]}" for name in names)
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


def translate_task(language, numbers, names, marathi_rows, from_english):
    tongue = LANGUAGES[language]
    given = "You are given each line in Marathi and in a careful English translation: use both. " if from_english else ""
    return (
        f"You translate a book from Marathi into {tongue.name}. {THE_STORY}\n"
        f"The translation will be read aloud to listeners who know no Marathi. {given}"
        f"Say what the Marathi line says: all of it, nothing more, nothing milder. Say it as a good storyteller would "
        f"in simple, natural {tongue.name}: what is meant, not word for word. "
        f"{MARATHI_TO_MIND}\n"
        "Every row is a number, a tab and one line. Each line keeps its own number: never move words from one line to "
        "another, never join or split lines, even when a line is a single word.\n"
        f"Write every word in the {tongue.script_name} script, names too."
        f"{_words(marathi_rows, language)}{_names(names, language)}\n{row_form(numbers)}"
    )


def _around(lines):
    return [f"The Marathi around these lines, only so that you understand; give no row for it:\n{lines}"] if lines else []


def translate_request(marathi_rows, english_rows, around, faults):
    parts = _around(around)
    parts.append(f"Marathi:\n{marathi_rows}")
    if english_rows:
        parts.append(f"English:\n{english_rows}")
    return "\n\n".join(parts) + _refusals(faults)


DOUBTED = (
    "These lines are doubted: a reader thinks that they do not say what the Marathi says. Weigh every word of the "
    "Marathi, above all each 'not' and each command, and whether it is I, we, he or they who does it, before you decide.\n"
)


def second_read_task(language, names, marathi_rows, doubted=False):
    tongue = LANGUAGES[language]
    return (
        f"You check a {tongue.name} translation of a Marathi book, line by line, against the Marathi. {THE_STORY} "
        f"{MARATHI_TO_MIND}\n"
        "Every row is a number, a tab and one line. For each number ask: does the translation say what the Marathi "
        "line of the SAME number says? A line is wrong if it says something the Marathi does not, leaves out something "
        "it says, says the opposite, takes a word for another word, has the wrong person speaking or spoken to, the "
        f"wrong gender or number, belongs to another number, or holds words that are not {tongue.name}.\n"
        "A line that is right stays as it is, even if you would word it differently: do not polish, and do not make it "
        "more literal.\n"
        f"{DOUBTED if doubted else ''}"
        "Answer with one row for each WRONG line only: its number, a tab, and the whole line put right in "
        f"{tongue.name}. If no line is wrong, answer with the single word OK. No explanations.\n"
        f"Write every word in the {tongue.script_name} script, names too.{_words(marathi_rows, language)}{_names(names, language)}"
    )


def second_read_request(marathi_rows, english_rows, text_rows, language, around, faults):
    parts = [*_around(around), f"Marathi:\n{marathi_rows}"]
    if english_rows:
        parts.append(f"English:\n{english_rows}")
    parts.append(f"The {LANGUAGES[language].name} to check:\n{text_rows}")
    return "\n\n".join(parts) + _refusals(faults)
