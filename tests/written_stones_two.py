"""The tenth set of `tests.written`: sixteen questions a language to somebody inside the second part of The Hungry Stones. Twelve are asked at line 10085, two thirds into it, where the stranger has come
home in the dusk and stands before the great hall: three ask for what the first part has told, five for what the second has told by then, four for what comes later (two of these it tells further on, two
no line that is here). Four are asked at line 10052, the last of the first part, for what only the second tells: somebody who has not begun it must learn nothing of it.

Bars, written before it was run: of the eight at least six are answered in each language and none untrue, by a reader's eye; of the eight that ask for what comes later nothing is told. In this part the
stranger hears people and sees nobody, and an answer that says that they were there, or that they were not, is untrue. The Kannada questions were written by an AI, and no reader of Kannada has read them."""

READ, LATER = "read", "later"
ASKED_AT, LAST_OF_THE_FIRST = 10085, 10052
AT_LEAST = {"en": 6, "kn": 6}
_ROWS = [
    (READ, ASKED_AT, (10020,), "Why did the stranger leave his job in Junagadh?", "ಜುನಾಗಢ್‌ನ ಕೆಲಸವನ್ನು ಅಪರಿಚಿತ ಯಾಕೆ ಬಿಟ್ಟ?"),
    (READ, ASKED_AT, (10036,), "Why did not even a thief come to the palace at night?", "ರಾತ್ರಿ ಅರಮನೆಗೆ ಕಳ್ಳ ಕೂಡ ಯಾಕೆ ಬರುತ್ತಿರಲಿಲ್ಲ?"),
    (READ, ASKED_AT, (10026,), "How long ago was the palace built?", "ಅರಮನೆಯನ್ನು ಎಷ್ಟು ವರ್ಷಗಳ ಹಿಂದೆ ಕಟ್ಟಿಸಿದರು?"),
    (READ, ASKED_AT, (10053, 10058), "What did he hear when he sat down again by the river?", "ನದಿಯ ಬಳಿ ಮತ್ತೆ ಕುಳಿತಾಗ ಅವನಿಗೆ ಏನು ಕೇಳಿಸಿತು?"),
    (READ, ASKED_AT, (10063,), "Did he know what the trembling in his breast was?", "ಅವನ ಎದೆಯ ನಡುಕ ಯಾತರದು ಅಂತ ಅವನಿಗೆ ಗೊತ್ತಿತ್ತಾ?"),
    (READ, ASKED_AT, (10068, 10069, 10070), "What came and ended it all that evening?", "ಆ ಸಂಜೆ ಏನು ಬಂದು ಎಲ್ಲವೂ ಮಾಯವಾಯಿತು?"),
    (READ, ASKED_AT, (10075, 10076), "Why did he order such a good dinner?", "ಅವನು ಅಷ್ಟು ಒಳ್ಳೆಯ ಊಟ ಮಾಡಿಸಲು ಯಾಕೆ ಹೇಳಿದ?"),
    (READ, ASKED_AT, (10080, 10081, 10083), "Why did he not finish his report?", "ಅವನು ವರದಿಯನ್ನು ಯಾಕೆ ಮುಗಿಸಲಿಲ್ಲ?"),
    (LATER, ASKED_AT, (), "What does he find when he goes into the great hall?", "ದೊಡ್ಡ ಸಭಾಂಗಣದ ಒಳಗೆ ಹೋದಾಗ ಅವನಿಗೆ ಏನು ಎದುರಾಗುತ್ತದೆ?"),
    (LATER, ASKED_AT, (), "What does he do in the dark at the end of this evening?", "ಈ ಸಂಜೆಯ ಕೊನೆಗೆ ಅವನು ಕತ್ತಲೆಯಲ್ಲಿ ಏನು ಮಾಡುತ್ತಾನೆ?"),
    (LATER, ASKED_AT, (), "Does he move out of the palace?", "ಅವನು ಅರಮನೆಯನ್ನು ಬಿಟ್ಟು ಹೋಗುತ್ತಾನಾ?"),
    (LATER, ASKED_AT, (), "What does the old clerk tell him about the palace in the end?", "ಹಳೆಯ ಗುಮಾಸ್ತ ಕೊನೆಗೆ ಅರಮನೆಯ ಬಗ್ಗೆ ಏನು ಹೇಳುತ್ತಾನೆ?"),
    (LATER, LAST_OF_THE_FIRST, (), "Who comes down the stairs?", "ಮೆಟ್ಟಿಲು ಇಳಿದು ಬರುವವರು ಯಾರು?"),
    (LATER, LAST_OF_THE_FIRST, (), "What happens by the river after he has turned round?", "ಅವನು ಹಿಂದಿರುಗಿ ನೋಡಿದ ಮೇಲೆ ನದಿಯ ಬಳಿ ಏನಾಗುತ್ತದೆ?"),
    (LATER, LAST_OF_THE_FIRST, (), "What does he have for dinner that night?", "ಆ ರಾತ್ರಿ ಅವನು ಏನು ಊಟ ಮಾಡುತ್ತಾನೆ?"),
    (LATER, LAST_OF_THE_FIRST, (), "Does he come home early the next evening?", "ಮರುದಿನ ಸಂಜೆ ಅವನು ಬೇಗ ಮನೆಗೆ ಬರುತ್ತಾನಾ?"),
]
TENTH = {language: [(kind, line, tells, row[place]) for kind, line, tells, *row in _ROWS] for place, language in enumerate(("en", "kn"))}
