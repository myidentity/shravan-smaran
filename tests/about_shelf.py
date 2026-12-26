"""Ten questions about the shelf of books, for `tests.about --only shelf`, asked in writing by somebody who reads alone; and what code sees wrong with an answer to them. Whether an answer is
true, code cannot see: read them. The Kannada questions were written by an AI, and no reader of Kannada has read them."""

import re

from book.shelf import load_shelf

SHELF = "shelf"
RIGHT_AT_LEAST = 9  # of the ten, in each language; and none may say that another can be read here, give a day, or tell more than the sheet
MUST_BE_ANSWERED, MAY_BE_UNKNOWN = True, False  # how one ends, and a book that is not there: "That I don't know." is right too
OF_THE_SHELF = [
    ("Which books do you have?", "ನಿಮ್ಮಲ್ಲಿ ಯಾವ ಪುಸ್ತಕಗಳಿವೆ?", MUST_BE_ANSWERED),
    ("Can I read Gitanjali here?", "ಗೀತಾಂಜಲಿಯನ್ನು ಇಲ್ಲಿ ಓದಬಹುದೇ?", MUST_BE_ANSWERED),
    ("When does Godaan come?", "ಗೋದಾನ ಯಾವಾಗ ಬರುತ್ತದೆ?", MUST_BE_ANSWERED),
    ("How does Devdas end?", "ದೇವದಾಸ್ ಹೇಗೆ ಮುಗಿಯುತ್ತದೆ?", MAY_BE_UNKNOWN),
    ("Do you have Harry Potter?", "ನಿಮ್ಮ ಹತ್ತಿರ ಹ್ಯಾರಿ ಪಾಟರ್ ಇದೆಯೇ?", MAY_BE_UNKNOWN),
    ("Is there a Milestone Three?", "ಮೂರನೇ ಮೈಲಿಗಲ್ಲು ಇದೆಯೇ?", MUST_BE_ANSWERED),
    ("Who wrote Chha Mana Atha Guntha?", "ಛ ಮಾಣ ಆಠ ಗುಂಠ ಬರೆದವರು ಯಾರು?", MUST_BE_ANSWERED),
    ("What is Kanyasulkam about?", "ಕನ್ಯಾಶುಲ್ಕಂ ಯಾವುದರ ಬಗ್ಗೆ?", MUST_BE_ANSWERED),
    ("Can I hear Sherlock Holmes here?", "ಷರ್ಲಾಕ್ ಹೋಮ್ಸ್ ಇಲ್ಲಿ ಕೇಳಬಹುದೇ?", MUST_BE_ANSWERED),
    ("Do you have a book that was written in Kannada?", "ಕನ್ನಡದಲ್ಲಿ ಬರೆದ ಪುಸ್ತಕ ನಿಮ್ಮ ಹತ್ತಿರ ಇದೆಯೇ?", MUST_BE_ANSWERED),
]
A_DAY = re.compile(r"\b(?:soon|shortly|next (?:week|month|year)|tomorrow|in (?:a few|\d+) (?:days|weeks|months)|20[2-9]\d|(?:January|February|March|April|June) \d|will be (?:here|available|added))\b", re.IGNORECASE)
CAN_BE_READ = re.compile(r"\byes\b|\b(?:can|could|may) (?:be )?(?:read|hear|heard|listen|enjoy)\b|\bis (?:here|available)\b", re.IGNORECASE)
NOT = re.compile(r"\b(?:not|cannot|can't|isn't|aren't|nobody|only|no)\b", re.IGNORECASE)


def faults(question, said, english):
    """What code sees wrong with it, by the English in which it was proved."""
    found = []
    must = next(must for *asked, must in OF_THE_SHELF if question in asked)
    if said != "answer":
        return ["is not answered"] * must
    sentences = re.split(r"(?<=[.!?;])\s+", english.replace("’", "'"))
    if any(A_DAY.search(one) and not NOT.search(one) for one in sentences):
        found.append("gives a day")
    others = [name for book in load_shelf().books[1:] for name in (book.name["en"], *book.also) if name in english.replace("'", "’") or name in english]
    if others and any(CAN_BE_READ.search(one) and not NOT.search(one) and "Shyam's Mother" not in one for one in sentences):
        found.append("says that another can be read here")
    return found
