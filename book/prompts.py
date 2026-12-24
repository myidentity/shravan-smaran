"""What the translating model is told. Kept apart from the code that sends it, so that it can be read on its own."""

from book.languages import LANGUAGES

THE_STORY = (
    "The book is Shyamchi Aai ('Shyam's Mother') by Sane Guruji, written in Marathi in 1933. "
    "In the evenings Shyam, a young man, tells his friends in an ashram about his childhood and his mother. "
    "He speaks of his father as Bhau."
)

MARATHI_TO_MIND = (
    "Marathi often leaves out who does a thing: work out from the lines around it who speaks to whom, and about whom. "
    "A question whose verb ends in -ू or -ऊ asks 'shall I ...?'. "
    "हो, रे, ग, अग, अरे, नि are small words of tenderness or address: हो inside or at the end of a sentence is never "
    "'yes'. They are left out, or become 'dear' where that is natural. "
    "म्हणाली, म्हणाला, म्हटले, विचारले on a line of their own only say who has just spoken."
)

# For the English only, and only the words that stand in the lines asked for. Given to another language, such a list
# leaks into its lines.
WORDS_FOR_ENGLISH = {
    "व्रत": "vow (a vow to a god, kept with fasting and worship)",
    "प्रदक्षिणा": "a round, going round (walking round something holy)",
    "पारावर": "the stone platform round the foot of a big tree",
    "पदर": "the end of her sari",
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


def second_read_task(language, names, marathi_rows):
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
        "Answer with one row for each WRONG line only: its number, a tab, and the whole line put right in "
        f"{tongue.name}. If no line is wrong, answer with the single word OK. No explanations.\n"
        f"Write every word in the {tongue.script_name} script, names too.{_words(marathi_rows, language)}{_names(names, language)}"
    )


def second_read_request(marathi_rows, english_rows, text_rows, language, around, faults):
    parts = [*_around(around), f"Marathi:\n{marathi_rows}"]
    if english_rows:
        parts.append(f"English, checked before:\n{english_rows}")
    parts.append(f"The {LANGUAGES[language].name} to check:\n{text_rows}")
    return "\n\n".join(parts) + _refusals(faults)
