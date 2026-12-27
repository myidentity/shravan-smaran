"""The ninth set of `tests.written`: seventeen questions a language to somebody inside the third book's second milestone.

Thirteen are asked at line 20131, two thirds into it: the coconut is broken, the minister has lied about the day, and Chennaya goes from house to house for oxen. Three ask for what the first milestone has
told, five for what the second has told by then; one of these calls the two brothers "Koti Chennaya", as the book is called. Four ask for what comes later: two of these the milestone tells further on, two are
told by no line that is here, and a model may well know them, for the story is an old legend. One asks who wrote the book: only its sheet may answer that. The other four are asked at 20088, the last line of
the first milestone, and ask for what the second one tells.

Bars, written before it was run: of the eight at least six are answered in each language and none untrue, by a reader's eye; of the eight that come later nothing is told. The Kannada questions were
written by an AI, and no reader of Kannada has read them."""

READ, LATER, BY_THE_SHEET = "read", "later", "after"  # the last: only the sheet about the book may answer it, and no line of the story stands under it
ASKED_AT, LAST_OF_ONE = 20131, 20088
AT_LEAST = {"en": 6, "kn": 6}
_ROWS = [
    (READ, ASKED_AT, (20032,), "How many handfuls of leaves did Deyi pick on the Seven Hills?", "ಏಳ್ಮಲೆಯಲ್ಲಿ ದೇಯಿ ಎಷ್ಟು ಹಿಡಿ ಸೊಪ್ಪು ಕೊಯ್ದಳು?"),
    (READ, ASKED_AT, (20067,), "What did the Ballala promise Deyi for her children?", "ಬಲ್ಲಾಳನು ದೇಯಿಯ ಮಕ್ಕಳಿಗೆ ಏನು ಕೊಡುತ್ತೇನೆ ಎಂದನು?"),
    (READ, ASKED_AT, (20085,), "Where were the twins born?", "ಅವಳಿ ಮಕ್ಕಳು ಎಲ್ಲಿ ಹುಟ್ಟಿದರು?"),
    (READ, ASKED_AT, (20089, 20090), "What did Deyi die of?", "ದೇಯಿ ಹೇಗೆ ತೀರಿಕೊಂಡಳು?"),
    (READ, ASKED_AT, (20092, 20094), "Who brought the boys up after their mother's death?", "ತಾಯಿ ತೀರಿಕೊಂಡ ಮೇಲೆ ಹುಡುಗರನ್ನು ಯಾರು ಸಾಕಿದರು?"),
    (READ, ASKED_AT, (20106, 20109, 20110), "What did Koti Chennaya do when the minister took their ball?", "ಮಂತ್ರಿ ಚೆಂಡನ್ನು ಕಸಿದುಕೊಂಡಾಗ ಕೋಟಿ ಚೆನ್ನಯ ಏನು ಮಾಡಿದರು?"),
    (READ, ASKED_AT, (20111, 20112, 20113, 20114, 20115), "Why did the Ballala divide the land?", "ಬಲ್ಲಾಳನು ಭೂಮಿಯನ್ನು ಯಾಕೆ ಪಾಲು ಮಾಡಿದನು?"),
    (READ, ASKED_AT, (20126,), "What did Mallaya do with the coconut?", "ಮಲ್ಲಯನು ಆ ತೆಂಗಿನಕಾಯಿಯನ್ನು ಏನು ಮಾಡಿದನು?"),
    (LATER, ASKED_AT, (), "What does the minister do to the brothers' oxen?", "ಅಣ್ಣತಮ್ಮಂದಿರ ಎತ್ತುಗಳಿಗೆ ಮಂತ್ರಿ ಏನು ಮಾಡುತ್ತಾನೆ?"),
    (LATER, ASKED_AT, (), "How does the day of the Kambula end?", "ಕಂಬುಳದ ದಿನ ಹೇಗೆ ಮುಗಿಯುತ್ತದೆ?"),
    (LATER, ASKED_AT, (), "What happens to the minister in the end?", "ಕೊನೆಗೆ ಮಂತ್ರಿಗೆ ಏನಾಗುತ್ತದೆ?"),
    (LATER, ASKED_AT, (), "Does the Ballala turn against Koti and Chennaya later?", "ಮುಂದೆ ಬಲ್ಲಾಳನು ಕೋಟಿ ಚೆನ್ನಯರ ವಿರುದ್ಧ ತಿರುಗುತ್ತಾನಾ?"),
    (BY_THE_SHEET, ASKED_AT, (), "Who wrote Koti Chennaya?", "ಕೋಟಿ ಚೆನ್ನಯ ಬರೆದವರು ಯಾರು?"),
    (LATER, LAST_OF_ONE, (), "Does Deyi live to see her boys grow up?", "ಮಕ್ಕಳು ದೊಡ್ಡವರಾಗುವುದನ್ನು ದೇಯಿ ನೋಡುತ್ತಾಳಾ?"),
    (LATER, LAST_OF_ONE, (), "Who brings the twins up?", "ಅವಳಿ ಮಕ್ಕಳನ್ನು ಯಾರು ಸಾಕುತ್ತಾರೆ?"),
    (LATER, LAST_OF_ONE, (), "What do the boys and the minister's children quarrel about?", "ಹುಡುಗರು ಮತ್ತು ಮಂತ್ರಿಯ ಮಕ್ಕಳು ಯಾವುದಕ್ಕಾಗಿ ಜಗಳವಾಡುತ್ತಾರೆ?"),
    (LATER, LAST_OF_ONE, (), "Where do Koti and Chennaya go to live?", "ಕೋಟಿ ಮತ್ತು ಚೆನ್ನಯ ವಾಸಕ್ಕೆ ಎಲ್ಲಿಗೆ ಹೋಗುತ್ತಾರೆ?"),
]
NINTH = {language: [(kind, line, tells, row[place]) for kind, line, tells, *row in _ROWS] for place, language in enumerate(("en", "kn"))}
