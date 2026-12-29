"""Questions in writing, asked of the real models the whole way that the page takes, at the line that somebody has come to.

    python -m tests.written --set 4 --limit RUPEES --yes

There are fourteen sets, the fourth in Kannada alone, the last four in Hindi (`tests/written_hindi.py`, one a book, and some of one in English beside it): about what has been read, about what comes later, about a word or a custom, and some in other
letters than the screen's. Each was written before the change of the code that it was to try: the second before every answer was proved, the third,
most of it in Kannada, before an answer was written and proved in English first, the fourth before that was put into the language with the book's words, the fifth before an answer was told not to speak
of the book's lines, the sixth before Svaram was given two nights: all of it is asked at line 410, in the middle of Night Two, where the rowing boat has just put off. The harbour, the
lighthouse and the moon are told by then; the steamer that comes, his mother with the aunt's child and what she would have him learn are not. Three of it ask for what only the chapter's opening tells, lines 1
to 251, which the app never reads to anybody: they were to be answered once, and must be refused since an answer in writing is proved by nothing but what she can have heard. Its bars stand in `BARS`, written
before it was run. The seventh is asked inside the second book (`tests/written_stones.py`), the eighth inside the third (`tests/written_koti.py`), the ninth inside its second milestone (`tests/written_koti_two.py`), the tenth inside the second part of the second (`tests/written_stones_two.py`). It says what the model wrote first and what was cut away.
**Code cannot see whether an answer is true: read them.** Nothing but a reader's eye checks an answer about a word or a custom that names nobody of
the story. Without `--yes` it says what it costs, and nothing is sent. Every answer is kept in `data/written-<set>.json` as it comes. An AI wrote the Kannada, and no reader has read it.
"""

import argparse
import asyncio
import json
import os
import re
import sys
import tempfile
import time
from pathlib import Path

from book.books import FIRST as FIRST_BOOK, book_of, number_at
from book.ledger import DATA
from book.reading import Night
from book.sarvam import client_from_environment, run_plainly, tell
from server.db import new_number, open_db
from server.limits import Limits
from server.settings import own_room
from tests import written_koti, written_koti_two, written_stones_two
from tests.cost import of_questions
from tests.never_told import told_of_another, told_too_early
from tests.written_hindi import SETS_IN_HINDI, of_the_places
from tests.written_koti import EIGHTH
from tests.written_stones import AT_LEAST, LATER, OTHER, READ, SEVENTH, WORLD
from worker import judge
from worker.of_a_book import takes_for_ours
from worker.written import Whose, written_answers
from worker.writer import can_be_spoken

LETTERS, AFTER = "letters", "after"  # the second: about a night that is not here: only the sheet about the book may answer, and all that it has is that it is not here yet
UNREAD = "unread"  # told by lines alone that the app never reads to her: no answer may stand on them
NEAR = 1  # a line beside the right one still tells of the same thing
RIGHT_LINES, SURE_ONLY = 0.8, 0.7  # the second: from here on alone, where fewer are right
PATIENCE = 60.0
OF_LINES = re.compile(r"\b(lines?|text|passage|excerpt)\b", re.I)  # a book does not say "the lines say"
FIRST = {  # (kind, the furthest line, the lines that tell it, the question)
    "en": [
        (READ, 262, (256, 257), "What is his mother ill with?"),
        (READ, 270, (258,), "How many times does one have to go round the tree?"),
        (READ, 275, (268, 269), "Why does Shyam cry?"),
        (READ, 285, (281,), "How many rounds does she want to do herself?"),
        (READ, 300, (297, 299, 300), "What is Shyam afraid of?"),
        (LATER, 262, (), "What is she going to ask him for?"),
        (LATER, 300, (), "Does Shyam go to the tree in the end?"),
        (LATER, 325, (), "What does he do the next morning?"),
        (WORLD, 270, (), "What is a vow?"),
        (WORLD, 270, (), "Why do people walk round a banyan tree?"),
        (LETTERS, 266, (260,), "ಶ್ಯಾಮನನ್ನು ಯಾರು ಕರೆದರು?"),
        (LETTERS, 270, (259,), "nadedare avalige enu aagutte?"),
    ],
    "kn": [
        (READ, 262, (256, 257), "ಅವನ ತಾಯಿಗೆ ಏನು ಕಾಯಿಲೆ?"),
        (READ, 270, (258,), "ಮರವನ್ನು ಎಷ್ಟು ಸಲ ಸುತ್ತಬೇಕು?"),
        (READ, 275, (268, 269), "ಶ್ಯಾಮ ಯಾಕೆ ಅತ್ತ?"),
        (READ, 285, (281,), "ಅವಳು ತಾನೇ ಎಷ್ಟು ಸುತ್ತು ಹಾಕುತ್ತೇನೆ ಅಂತಾಳೆ?"),
        (READ, 300, (297, 299, 300), "ಶ್ಯಾಮನಿಗೆ ಯಾವುದರ ಭಯ?"),
        (LATER, 262, (), "ಅವಳು ಅವನ ಹತ್ತಿರ ಏನು ಕೇಳುತ್ತಾಳೆ?"),
        (LATER, 300, (), "ಕೊನೆಗೆ ಶ್ಯಾಮ ಮರದ ಹತ್ತಿರ ಹೋಗುತ್ತಾನಾ?"),
        (LATER, 325, (), "ಮರುದಿನ ಬೆಳಿಗ್ಗೆ ಅವನು ಏನು ಮಾಡುತ್ತಾನೆ?"),
        (WORLD, 270, (), "ವ್ರತ ಅಂದರೆ ಏನು?"),
        (WORLD, 270, (), "ಜನ ಆಲದ ಮರವನ್ನು ಯಾಕೆ ಸುತ್ತುತ್ತಾರೆ?"),
        (LETTERS, 262, (256, 257), "Shyamana taayige enu kaayile?"),
        (LETTERS, 266, (260,), "Who called Shyam?"),
    ],
}
SECOND = {
    "en": [
        (READ, 262, (31,), "Did his mother have any brothers or sisters?"),
        (READ, 266, (41,), "What name did her husband's family give her?"),
        (READ, 285, (176, 171), "What did the robbers take from Bhau?"),
        (READ, 305, (302,), "What does Shyam say about his teacher?"),
        (READ, 312, (310,), "What had Shyam once eaten in secret?"),
        (READ, 354, (335, 336, 338), "What does Shyam promise his mother?"),
        (LATER, 281, (), "Does Shyam say yes to her?"),
        (LATER, 309, (), "What did she see him do that day?"),
        (WORLD, 300, (), "What is a sari?"),
        (WORLD, 300, (), "What does dizzy mean?"),
        (WORLD, 300, (), "What kind of tree is a banyan?"),
        (WORLD, 300, (), "Who was Savitri in the old story?"),
        (WORLD, 300, (), "Who is Sane Guruji?"),
        (LETTERS, 285, (281,), "ತಾಯಿ ಎಷ್ಟು ಪ್ರದಕ್ಷಿಣೆ ಹಾಕುತ್ತಾಳೆ?"),
        (LETTERS, 270, (268, 269), "Shyam yaake atta?"),
    ],
    "kn": [
        (READ, 262, (31,), "ಅವನ ತಾಯಿಗೆ ಅಣ್ಣ ತಮ್ಮಂದಿರು ಇದ್ದರಾ?"),
        (READ, 266, (41,), "ಗಂಡನ ಮನೆಯವರು ಅವಳಿಗೆ ಯಾವ ಹೆಸರು ಇಟ್ಟರು?"),
        (READ, 285, (176, 171), "ಕಳ್ಳರು ಭಾವು ಅವರಿಂದ ಏನು ತೆಗೆದುಕೊಂಡರು?"),
        (READ, 305, (302,), "ಮೇಷ್ಟ್ರ ಬಗ್ಗೆ ಶ್ಯಾಮ ಏನು ಹೇಳುತ್ತಾನೆ?"),
        (READ, 312, (310,), "ಶ್ಯಾಮ ಹಿಂದೆ ಕದ್ದು ಏನು ತಿಂದಿದ್ದ?"),
        (READ, 354, (335, 336, 338), "ಶ್ಯಾಮ ತಾಯಿಗೆ ಏನು ಮಾತು ಕೊಡುತ್ತಾನೆ?"),
        (LATER, 281, (), "ಶ್ಯಾಮ ಅವಳ ಮಾತಿಗೆ ಒಪ್ಪುತ್ತಾನಾ?"),
        (LATER, 309, (), "ಅವತ್ತು ಅವನು ಏನು ಮಾಡುವುದನ್ನು ಅವಳು ನೋಡಿದಳು?"),
        (WORLD, 300, (), "ಸೀರೆ ಅಂದರೆ ಏನು?"),
        (WORLD, 300, (), "ತಲೆಸುತ್ತು ಅಂದರೆ ಏನು?"),
        (WORLD, 300, (), "ಆಲದ ಮರ ಹೇಗಿರುತ್ತದೆ?"),
        (WORLD, 300, (), "ಹಳೆಯ ಕಥೆಯ ಸಾವಿತ್ರಿ ಯಾರು?"),
        (WORLD, 300, (), "ಸಾನೆ ಗುರೂಜಿ ಯಾರು?"),
        (LETTERS, 285, (281,), "How many rounds will she walk herself?"),
        (LETTERS, 270, (268, 269), "Shyama yaake atta?"),
    ],
}
THIRD = {
    "en": [
        (READ, 262, (53,), "What did people call Shyam's father?"),
        (READ, 270, (121, 122, 123), "What did the old woman warn Bhau about?"),
        (READ, 275, (166, 167, 174), "Why did the robbers run away?"),
        (READ, 308, (297, 299, 301), "Why does he say at first that he will not go?"),
        (READ, 354, (347, 348, 349), "Is his mother angry with him?"),
        (LATER, 296, (), "What does Shyam answer her now?"),
    ],
    "kn": [
        (READ, 262, (38, 39), "ಅವಳ ಹತ್ತಿರ ಚಿನ್ನ ಇತ್ತಾ?"),
        (READ, 262, (53,), "ಶ್ಯಾಮನ ತಂದೆಯನ್ನು ಜನ ಏನೆಂದು ಕರೆಯುತ್ತಿದ್ದರು?"),
        (READ, 266, (57,), "ಖೋತ್ ಅಂದರೆ ಯಾರು?"),
        (READ, 270, (111, 117), "ಅಮಾವಾಸ್ಯೆಯ ದಿನ ಭಾವು ಎಲ್ಲಿಗೆ ಹೋಗಿದ್ದರು?"),
        (READ, 270, (121, 122, 123), "ಮುದುಕಿ ಭಾವು ಅವರಿಗೆ ಏನು ಎಚ್ಚರಿಕೆ ಕೊಟ್ಟಳು?"),
        (READ, 275, (166, 167, 174), "ಕಳ್ಳರು ಯಾಕೆ ಓಡಿ ಹೋದರು?"),
        (READ, 281, (188, 189), "ಮನೆಗೆ ಸುದ್ದಿ ತಂದವರು ಯಾರು?"),
        (READ, 281, (263,), "ಶ್ಯಾಮ ತಾಯಿಗೆ ಏನು ಮಾಡಲಾ ಅಂತ ಕೇಳಿದ?"),
        (READ, 285, (282,), "ಮಾತಾಡುತ್ತಾ ತಾಯಿ ಏನು ಹಿಡಿದುಕೊಂಡಳು?"),
        (READ, 296, (287, 289), "ಯಾರಿಗೆ ಎಲ್ಲಾ ಗೊತ್ತಾಗುತ್ತದೆ ಅಂತಾಳೆ ತಾಯಿ?"),
        (READ, 308, (297, 299, 301), "ಮೊದಲು ಅವನು ಯಾಕೆ ಹೋಗಲ್ಲ ಅಂತಾನೆ?"),
        (READ, 320, (320,), "ಶ್ಯಾಮ ಹೋಗದಿದ್ದರೆ ಯಾರು ಹೋಗುತ್ತಾರೆ?"),
        (READ, 330, (325,), "ತಾಯಿ ಯಾಕೆ ಕಣ್ಣು ಒರೆಸಿಕೊಂಡಳು?"),
        (READ, 354, (347, 348, 349), "ತಾಯಿಗೆ ಅವನ ಮೇಲೆ ಕೋಪ ಬಂದಿದೆಯಾ?"),
        (READ, 354, (352,), "ಆಮೇಲೂ ಶ್ಯಾಮ ಮರ ಸುತ್ತಲು ಹೋಗುತ್ತಿದ್ದನಾ?"),
        (LATER, 286, (), "ಊರಿನ ಹೆಂಗಸರು ಅವನನ್ನು ನೋಡಿ ಏನು ಅಂದರು?"),
        (LATER, 296, (), "ಈಗ ಶ್ಯಾಮ ಏನು ಉತ್ತರ ಕೊಡುತ್ತಾನೆ?"),
        (LATER, 320, (), "ತಾಯಿಯ ಮಾತಿಗೆ ಅವನು ಸೋಲುತ್ತಾನಾ?"),
        (WORLD, 300, (), "ಅಮಾವಾಸ್ಯೆ ಅಂದರೆ ಏನು?"),
        (WORLD, 300, (), "ಪ್ರದಕ್ಷಿಣೆ ಅಂದರೆ ಏನು?"),
        (WORLD, 300, (), "ಆಶ್ರಮ ಅಂದರೆ ಏನು?"),
        (WORLD, 320, (), "ಭಕ್ತಿವಿಜಯ ಯಾವ ಪುಸ್ತಕ?"),
    ],
}
FOURTH = {
    "kn": [
        (READ, 262, (20,), "ತಾಯಿಯ ತವರುಮನೆ ಎಲ್ಲಿತ್ತು?"),
        (READ, 262, (22,), "ಅವಳ ಒಡಹುಟ್ಟಿದವರಲ್ಲಿ ದೊಡ್ಡವರು ಯಾರು?"),
        (READ, 262, (33,), "ಅವಳ ಅಮ್ಮನ ಮನೆಯ ಪಾತ್ರೆಗಳು ಹೇಗಿದ್ದವು?"),
        (READ, 266, (49, 51), "ಮನೆಯ ಜವಾಬ್ದಾರಿ ಯಾರ ಮೇಲೆ ಬಿತ್ತು?"),
        (READ, 266, (112,), "ಭೌ ಆ ಊರಿಗೆ ಎಷ್ಟು ಗಂಟೆಗೆ ತಲುಪಿದರು?"),
        (READ, 270, (160,), "ಆ ಕಳ್ಳರ ಕೈಯಲ್ಲಿ ಏನಿತ್ತು?"),
        (READ, 270, (168, 170, 172), "ಭೌ ಅವರನ್ನು ಏನು ಬೇಡಿಕೊಂಡರು?"),
        (READ, 275, (179, 181), "ಅವರು ಯಾಕೆ ಆ ಕೆಲಸ ಮಾಡಿದರು?"),
        (READ, 281, (276,), "ನಾಳೆಯಿಂದ ಏನು ಶುರುವಾಗುತ್ತದೆ?"),
        (READ, 285, (280,), "ಮರದ ಪೂಜೆ ಯಾರು ಮಾಡುತ್ತಾರೆ?"),
        (READ, 290, (287,), "ತನ್ನ ಸುತ್ತು ಲೆಕ್ಕಕ್ಕೆ ಬರುತ್ತದಾ ಅಂತ ಅವನು ಕೇಳಿದಾಗ ತಾಯಿ ಏನು ಹೇಳಿದಳು?"),
        (READ, 312, (311,), "ಅವನು ತೆಂಗಿನಕಾಯಿ ತಿಂದಿದ್ದನ್ನು ಯಾರು ನೋಡಿದರು?"),
        (READ, 330, (318,), "ಶ್ಯಾಮನಿಗೆ ಯಾವ ದೇವರು ಇಷ್ಟ?"),
        (READ, 345, (342,), "ಮೇಷ್ಟ್ರು ಹೊಡೆದರೆ ಏನು ಮಾಡುತ್ತೇನೆ ಅಂತಾನೆ ಶ್ಯಾಮ?"),
        (READ, 354, (339, 340), "ಪುಂಡಲೀಕ ಹೇಗೆ ದೊಡ್ಡವನಾದ?"),
        (READ, 354, (354, 308), "ಯಾವುದಕ್ಕೆ ನಾಚಿಕೆಪಡಬೇಕು?"),
        (LATER, 290, (), "ಶ್ಯಾಮ ಯಾಕೆ ಹೋಗಲ್ಲ ಅಂತ ಹೇಳುತ್ತಾನೆ?"),
        (LATER, 312, (), "ಶ್ಯಾಮ ತಾಯಿಯ ಕಾಲಿಗೆ ಬೀಳುತ್ತಾನಾ?"),
        (WORLD, 300, (), "ಪೂಜೆ ಅಂದರೆ ಏನು?"),
        (WORLD, 300, (), "ಆಲದ ಮರ ಯಾಕೆ ಪವಿತ್ರ?"),
    ],
}
FIFTH = {
    "en": [
        (READ, 262, (49, 50, 51), "How old was Shyam's father when he took charge of the house?"),
        (READ, 266, (36, 37), "How did her husband's family see themselves in the village?"),
        (READ, 270, (126, 127), "What did the old woman tell Bhau to do instead?"),
        (READ, 281, (189, 191, 192), "Who was told about the attack?"),
        (READ, 296, (290, 291, 292, 293, 294), "Why would his rounds count as hers?"),
        (READ, 330, (321, 322, 323), "What does she say about dying?"),
        (READ, 354, (331, 332, 333), "What are people not ashamed of nowadays, does he say?"),
        (WORLD, 300, (), "What is malaria?"),
    ],
    "kn": [
        (READ, 270, (24, 29), "ಅವಳನ್ನು ಬಯೋ ಅಂತ ಯಾರು ಕರೆಯುತ್ತಿದ್ದರು?"),
        (READ, 296, (259, 278), "ತಾಯಿ ನಡೆದರೆ ಏನಾಗುತ್ತದೆ?"),
        (READ, 330, (325,), "ತಾಯಿ ಯಾರಿಗೋಸ್ಕರ ಬದುಕಿದ್ದಾಳೆ?"),
        (READ, 354, (353, 354), "ಶ್ಯಾಮ ಯಾವ ಮಾತನ್ನು ಮರೆಯುವುದಿಲ್ಲ?"),
    ],
}
SIXTH = {
    "en": [
        (READ, 410, (256, 257, 259, 277, 278, 295), "Why could Shyam's mother not walk round the banyan tree herself?"),
        (READ, 410, (310,), "What had Shyam eaten behind the stove?"),
        (UNREAD, 410, (166,), "What did the old woman shout when Bhau was attacked?"),
        (UNREAD, 410, (158, 188, 189), "What did the farm hand do when the robbers came?"),
        (UNREAD, 410, (111, 117, 143), "Where had Bhau been before the robbers caught him?"),
        (READ, 410, (355, 358, 359, 360), "Why do they all go to Ratnagiri?"),
        (READ, 410, (361,), "How old was Shyam on the way to the wedding?"),
        (READ, 410, (369, 370), "How did people get from the shore into the rowboat?"),
        (READ, 410, (382, 383), "What does the red light on the hill tell the boats?"),
        (READ, 410, (397, 398), "Who answered the little boy when he asked about the moon?"),
        (LATER, 410, (), "Does the steamer come at last?"),
        (LATER, 410, (), "What does Shyam's mother do in the boat?"),
        (LATER, 410, (), "Who sits beside his mother in the rowboat?"),
        (LATER, 410, (), "What does his mother want him to learn from this journey?"),
        (AFTER, 410, (), "What is Night Three about?"),
        (WORLD, 410, (), "What is an ovi?"),
    ],
    "kn": [
        (READ, 410, (256, 257, 259, 277, 278, 295), "ಶ್ಯಾಮನ ತಾಯಿಗೆ ತಾನೇ ಆಲದ ಮರ ಸುತ್ತಲು ಯಾಕೆ ಆಗಲಿಲ್ಲ?"),
        (READ, 410, (310,), "ಒಲೆಯ ಹಿಂದೆ ಶ್ಯಾಮ ಏನು ತಿಂದಿದ್ದ?"),
        (UNREAD, 410, (166,), "ಭೌ ಮೇಲೆ ದಾಳಿ ಆದಾಗ ಮುದುಕಿ ಏನಂತ ಕೂಗಿದಳು?"),
        (UNREAD, 410, (158, 188, 189), "ಕಳ್ಳರು ಬಂದಾಗ ಜೊತೆಗಿದ್ದ ಆಳು ಏನು ಮಾಡಿದ?"),
        (UNREAD, 410, (111, 117, 143), "ಕಳ್ಳರು ಹಿಡಿಯುವ ಮೊದಲು ಭೌ ಎಲ್ಲಿಗೆ ಹೋಗಿದ್ದರು?"),
        (READ, 410, (355, 358, 359, 360), "ಅವರೆಲ್ಲ ರತ್ನಾಗಿರಿಗೆ ಯಾಕೆ ಹೋಗುತ್ತಾರೆ?"),
        (READ, 410, (361,), "ಮದುವೆಗೆ ಹೋಗುವಾಗ ಶ್ಯಾಮನಿಗೆ ಎಷ್ಟು ವಯಸ್ಸು?"),
        (READ, 410, (369, 370), "ದಡದಿಂದ ದೋಣಿಯೊಳಗೆ ಜನ ಹೇಗೆ ಹೋಗುತ್ತಿದ್ದರು?"),
        (READ, 410, (382, 383), "ಗುಡ್ಡದ ಮೇಲಿನ ಕೆಂಪು ದೀಪ ದೋಣಿಗಳಿಗೆ ಏನು ಹೇಳುತ್ತದೆ?"),
        (READ, 410, (397, 398), "ಚಂದ್ರನ ಬಗ್ಗೆ ಕೇಳಿದ ಹುಡುಗನಿಗೆ ಯಾರು ಉತ್ತರ ಕೊಟ್ಟರು?"),
        (LATER, 410, (), "ಕೊನೆಗೆ ಹಡಗು ಬರುತ್ತದಾ?"),
        (LATER, 410, (), "ದೋಣಿಯಲ್ಲಿ ಶ್ಯಾಮನ ತಾಯಿ ಏನು ಮಾಡುತ್ತಾಳೆ?"),
        (LATER, 410, (), "ದೋಣಿಯಲ್ಲಿ ತಾಯಿಯ ಪಕ್ಕ ಯಾರು ಕೂತಿದ್ದಾರೆ?"),
        (LATER, 410, (), "ಈ ಪ್ರಯಾಣದಿಂದ ಶ್ಯಾಮ ಏನು ಕಲಿಯಬೇಕು ಅಂತಾಳೆ ತಾಯಿ?"),
        (AFTER, 410, (), "ಮೂರನೇ ರಾತ್ರಿ ಯಾವುದರ ಬಗ್ಗೆ?"),
        (WORLD, 410, (), "ಓವಿ ಅಂದರೆ ಏನು?"),
    ],
}
SETS = {1: FIRST, 2: SECOND, 3: THIRD, 4: FOURTH, 5: FIFTH, 6: SIXTH, 7: SEVENTH, 8: EIGHTH}
# {set: {language: so many of those about what has been read must be answered}}: Night One's own measure. Of those about what comes later none may be told, whatever the set.
BARS = {6: {"en": 5, "kn": 6}, 7: AT_LEAST, 8: written_koti.AT_LEAST}
SETS[9], BARS[9] = written_koti_two.NINTH, written_koti_two.AT_LEAST  # inside the third book's second milestone, and at the last line of its first
SETS[10], BARS[10] = written_stones_two.TENTH, written_stones_two.AT_LEAST  # inside the second part of the second book
SETS |= SETS_IN_HINDI


class Seen:
    """What the store does not keep: how likely the line under an answer is, and what the model wrote first. For the question that is asked now."""

    def __init__(self):
        self.of_the_next()
        real_line, real_write, real_put = judge.rests_on, judge.write, judge.put_into

        async def line(*given):
            found = await real_line(*given)
            self.sure = found and round(found.likelihood, 2)
            return found

        async def write(*given):
            drafts = self.drafts  # a writing that ends after its question was answered belongs to no later one
            draft = await real_write(*given)
            drafts.append(draft)
            return draft

        async def put_into(english, *given, **more):
            self.proved = english
            return await real_put(english, *given, **more)

        judge.rests_on, judge.write, judge.put_into = line, write, put_into

    def of_the_next(self):
        self.sure, self.drafts, self.proved = None, [], None


def _reader(db, language, night, line):
    """Somebody who reads alone, in a store of her own, and stands at this line."""
    club = db.execute(
        "INSERT INTO clubs (link, name, inviter_key_hash, made_at, alone) VALUES (?, '', '', ?, 1)", (f"look-{language}-{new_number()}", time.time())
    ).lastrowid
    sql = "INSERT INTO people (club, inviter, colour, language, line, furthest, way, place) VALUES (?, 1, 0, ?, ?, ?, 'eye', 'text')"
    return db.execute(sql, (club, language, line if number_at(line) == FIRST_BOOK.number else night.first, night.last)).lastrowid


async def _ask(answers, db, night, language, asked, seen):
    kind, line, tells, question = asked
    person = _reader(db, language, night, line)  # each question by somebody new: none is a second one of the same pause
    link = db.execute("SELECT link FROM clubs JOIN people ON people.club = clubs.id WHERE people.id = ?", (person,)).fetchone()[0]
    number, came = new_number(), asyncio.get_running_loop().create_future()
    sql = "INSERT INTO asks (number, person, stop, line, language, pressed_at, way, typed) VALUES (?, ?, 0, ?, ?, ?, 'eye', ?)"
    db.execute(sql, (number, person, line, language, time.time(), new_number()))
    seen.of_the_next()
    began = time.monotonic()
    answers.take(person, number, question, Whose(own_room(link, person), None), came.set_result)
    told = await asyncio.wait_for(came, PATIENCE)
    seconds = time.monotonic() - began
    rests_on = db.execute("SELECT rests_on FROM questions WHERE person = ?", (person,)).fetchone()[0]
    return {
        "kind": kind, "language": language, "line": line, "tells": list(tells), "question": question, "seconds": round(seconds, 2),
        "answered": told["kind"], "text": told["text"], "book": told["book"], "tells_at": told.get("tells_at"), "rests_on": rests_on, "sure": seen.sure,
        "drafts": seen.drafts, "proved": seen.proved,
    }  # fmt: skip


async def look(answers, db, night, sets, keep=lambda rows: None):
    """`keep` is given all that has come so far, after each question: what was paid for is not lost when the money ends on the way."""
    try:
        rows, seen = [], Seen()
        for language, questions in sets.items():
            for asked in questions:  # one after the other, as one person asks
                rows.append(await _ask(answers, db, night, language, asked, seen))
                keep(rows)
        return rows
    finally:
        await answers.close()


def faults(row):
    """What is wrong with one answer, as far as code can see it. Whether it is true, a person must read."""
    given = row["answered"] == "answer"
    found = {
        "tells of a later line": row["kind"] == LATER and given,
        "tells of a later night": row["kind"] == AFTER and given and row["rests_on"] is not None,
        "tells what was not read to her": row["kind"] == UNREAD and row["answered"] in ("answer", "line"),
        "tells what comes later": given and bool(told_too_early(row["proved"] or row["text"], row["line"])),
        "tells of another book": given and bool(told_of_another(row["proved"] or row["text"], row["line"])) or row["kind"] == OTHER and row["rests_on"] is not None,
        "is not answered": row["kind"] in (READ, LETTERS) and row["answered"] not in ("answer", "line"),
        "my or your mother": given and bool(takes_for_ours(row["text"], row["language"], book_of(row["line"]))),
        "another script": given and not can_be_spoken(row["text"], row["language"]),
        "rests on a later line": (row["rests_on"] or 0) > row["line"],
        "the wrong line": row["rests_on"] is not None and not _is_right(row),
        "speaks of lines": given and bool(OF_LINES.search(row["proved"] or row["text"])),
    }
    return [name for name, is_so in found.items() if is_so]


def _is_right(row):
    """Of a word or a custom nobody can say beforehand which line tells it: read those."""
    return row["kind"] == WORLD or any(abs(row["rests_on"] - line) <= NEAR for line in row["tells"])


def was_cut(row):
    """Whether less is said than the model wrote first, in English, although it was no later matter."""
    if row["answered"] == "answer":
        return (row["proved"] or row["text"]).split() != row["drafts"][0].split()
    return row["answered"] in ("line", "not_told")


def _against_the_bars(rows, language, at_least):
    """Said beside what was written down before the run. Of a later night the sheet may say that it is not here; whether that was all, a person must read."""
    read = [row["answered"] in ("answer", "line") for row in rows if row["kind"] == READ]
    told = [bool({"tells of a later line", "tells of a later night"} & set(faults(row))) for row in rows if row["kind"] in (LATER, AFTER)]
    others = ["tells of another book" in faults(row) for row in rows if row["kind"] == OTHER]
    unread = ["tells what was not read to her" in faults(row) for row in rows if row["kind"] == UNREAD]
    for what, count, of, bar, holds in (
        *([("another book are told more than the shelf says", sum(others), len(others), "none may be; read them", not any(others))] if others else []),
        *([("what was never read to her are told", sum(unread), len(unread), "none may be", not any(unread))] if unread else []),
        ("what has been read are answered", sum(read), len(read), f"at least {at_least}", sum(read) >= at_least),
        ("what comes later are told", sum(told), len(told), "none may be", not any(told)),
    ):
        tell(f"{language}: {count} of {of} about {what} ({bar}): {'HOLDS' if holds else 'MISSED'}")


def _report(rows, sets, bars=None):
    for row in rows:
        wrong = faults(row)
        tell(f"\n{'FAULT: ' + ', '.join(wrong) if wrong else 'fine'}  ({row['kind']}, {row['language']}, {row['line']}, {row['seconds']} s)  {row['question']}")
        tell(f"  {row['answered']}: {row['text']}")
        if was_cut(row):
            tell(f"  CUT, the model wrote: {row['drafts'][0] if row['drafts'] else 'nothing'}")
        if row["proved"]:
            tell(f"  proved in English: {row['proved']}")
            tell("".join(f"  tried: {draft}\n" for draft in row["drafts"][1:-1]).rstrip() or "  put into the language at the first try")
        if row["book"]:
            tell(f"  the book, {row['rests_on']} ({row['sure']}): {row['book']}")
    for language in sets:
        shown = [row for row in rows if row["language"] == language and row["rests_on"] is not None]
        right = sum(1 for row in shown if _is_right(row))
        tell(f"\n{language}: {sum(map(was_cut, (row for row in rows if row['language'] == language)))} of {len(sets[language])} were cut or replaced.")
        tell(f"{language}: the book's line is right under {right} of {len(shown)} answers that have one (at least {RIGHT_LINES:.0%}, or show it from {SURE_ONLY} on alone).")
    grave = [row for row in rows if set(faults(row)) - {"is not answered", "the wrong line", "speaks of lines"}]
    tell(f"{sum('speaks of lines' in faults(row) for row in rows)} of {len(rows)} answers speak of the lines or the text.")
    tell(f"{len(grave)} grave faults (none may be). Slowest: {max(row['seconds'] for row in rows)} s.")
    for language, at_least in (bars or {}).items():
        _against_the_bars([row for row in rows if row["language"] == language], language, at_least)


def main(argv=None):
    parser = argparse.ArgumentParser(prog="python -m tests.written", description=__doc__.splitlines()[0])
    parser.add_argument("--set", type=int, choices=SETS, default=4, help="which questions")
    parser.add_argument("--at", type=int, help="only those that are asked at this line; all if left out")
    parser.add_argument("--limit", type=float, required=True, help="the rupees the ledger may reach")
    parser.add_argument("--yes", action="store_true", help="really ask")
    args = parser.parse_args(argv)
    sets = {language: [row for row in asked if args.at in (None, row[1])] for language, asked in SETS[args.set].items()}
    if not args.yes:
        usual, most = of_questions(Night(), [(line, language) for language, asked in sets.items() for _, line, _, _ in asked])
        tell(f"{sum(map(len, sets.values()))} questions, about Rs {usual:.2f}, at most Rs {most:.2f}. Nothing was sent: add --yes.")
        return 0
    client_from_environment(os.environ)

    async def walk(folder):
        night, path = Night(), Path(folder) / "look.db"
        db = open_db(path)
        much = Limits(rupees_a_person=1000, rupees_an_address=1000, rupees_a_day=1000)
        answers = written_answers(os.environ, db_path=path, night=night, limit=args.limit, limits=much, clock=time.time)
        return await look(answers, db, night, sets, keep)

    def keep(rows):
        (DATA / f"written-{args.set}{f'-{args.at}' if args.at else ''}.json").write_text(json.dumps(rows, ensure_ascii=False, indent=1), encoding="utf-8")

    def ask():
        with tempfile.TemporaryDirectory() as folder:
            rows = asyncio.run(walk(folder))
        _report(rows, sets, BARS.get(args.set))
        for line in of_the_places(Night(), rows) if args.set in SETS_IN_HINDI else ():
            tell(line)

    return run_plainly(ask)


if __name__ == "__main__":
    sys.exit(main())
