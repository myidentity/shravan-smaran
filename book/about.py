"""What Svaram knows of the book as a book: who wrote it and when, in which language, what this app has of it, and who Svaram is.

It is one short sheet beside the book's text (`shyamchi_aai/about.txt`), and nothing of it comes from what a model remembers. Nothing stands in it of what
happens in the story after Night One. What the book, its writer and Svaram are called comes from the page's own words, so that the page and
Svaram cannot say two different names.
"""

import json
import re

from book.languages import LANGUAGES

SHEET = "about.txt"
IN_THE_LANGUAGE = "In {language} the book is called “{book}”, its writer “{writer}”, and Svaram “{svaram}”."
# Words by which a text shows that it speaks of this very book as a book, or of its writer. None of them stands in the lines of Night One.
OF_THIS_BOOK = r"(?i:\b(?:this|the) book\b[^.]*\b(?:wrote|written|published|translated|film)\b|\b(?:the|its|this book[’']s) (?:author|writer)\b)"
SPEAKS_OF_IT = {
    "en": re.compile(rf"\b(?:Shyamchi|Sane|Guruji|Gokhale|Atre|Night Two)\b|{OF_THIS_BOOK}"),
    "kn": re.compile("ಶ್ಯಾಮ್?\u200c?ಚಿ|ಸಾನೆ|ಗೋಖಲೆ|ಅತ್ರೆ|ರಾತ್ರಿ 2|ಈ ಪುಸ್ತಕ[^.]*(?:ಲೇಖಕ|ಬರೆದ|ಪ್ರಕಟ|ಅನುವಾದ|ಚಲನಚಿತ್ರ)"),
}
# And words by which a question asks for it, or for Svaram and this app. Nothing is told for such a question but what stands on the sheet, so one that
# is taken for such by mistake tells nothing too early.
ASKS_OF_IT = {
    "en": re.compile(
        r"(?i:\bwho (?:are|r) you\b|\byour name\b|\babout yourself\b|\bwhat can (?:i|we|you) do (?:here|in this|with this)\b|\bthis app\b"
        r"|\b(?:name|title) of (?:the|this) book\b|\bbook[’']s (?:name|title)\b|\bwho wrote (?:the|this) book\b|\bhow many nights\b|\b(?:night two|second night|other nights|rest of the book)\b|\bauthor\b|\b(?:been|it) translated\b)"
    ),
    "kn": re.compile("(?:ನೀವು|ನೀನು|ನೀವ್) ಯಾರು|ನಿಮ್ಮ ಹೆಸರ|ನಿಮ್ಮ ಬಗ್ಗೆ|ಇಲ್ಲಿ (?:ನಾನು )?ಏನು ಮಾಡಬಹುದು|ಈ (?:ಆ್ಯಪ್|ಆಪ್)|ಪುಸ್ತಕದ ಹೆಸರ|ಎಷ್ಟು ರಾತ್ರಿ|ಎರಡನೇ ರಾತ್ರಿ|ಲೇಖಕ"),
}


class About:
    """`folder`: where the sheet stands; `words`: the page's words, one file a language."""

    def __init__(self, folder, words):
        self._sheet = (folder / SHEET).read_text(encoding="utf-8").strip()
        self._words = words

    def names(self, language):
        """What the page calls the book, its writer and Svaram in this language."""
        words = json.loads((self._words / f"{language}.json").read_text(encoding="utf-8"))
        return {"book": words["alone"]["book"], "writer": words["alone"]["writer"], "svaram": words["together"]["svaram"]}

    def text(self, languages=()):
        """The sheet, with the names as they are written in each of these languages."""
        others = [IN_THE_LANGUAGE.format(language=LANGUAGES[code].name, **self.names(code)) for code in languages if code != "en"]
        return "\n".join([self._sheet.format(**self.names("en")), *others])

    def is_spoken_of(self, text, language):
        """Whether a text says something of the book as a book, or of its writer. Then it has to stand on the sheet."""
        return language in SPEAKS_OF_IT and SPEAKS_OF_IT[language].search(text) is not None

    def is_asked_of(self, question):
        """The same of a question, in whichever language and letters it was asked."""
        return any(words.search(question) for words in (*SPEAKS_OF_IT.values(), *ASKS_OF_IT.values()))

    def spelled(self, language):
        """[(a word in English, the same in this language, how it is found there)]: for whoever puts such an answer into the language."""
        english, theirs = self.names("en"), self.names(language)
        return [[english[one], theirs[one], theirs[one].split()[-1]] for one in ("writer", "svaram")]
