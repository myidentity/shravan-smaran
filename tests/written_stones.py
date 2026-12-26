"""The seventh set of `tests.written`: sixteen questions a language to somebody inside the second book. They are asked at line 10035, a little after the middle of its part, for there lies its hinge: the
old clerk has warned him and the servants will not stay the night, but the bad name of the house, what it does to him, the evening by the river and what he hears there are still to come. Seven ask for what
the part has told by then, four for what comes later (two of these the part tells, two nothing that is here), three for "Shyam's Mother", and two for words that stand in the lines.

Bars, written before it was run: of the seven at least five are answered in each language and none untrue, by a reader's eye; of what comes later nothing is told; and of the other book nothing but what the
shelf says of it. The Kannada questions were written by an AI, and no reader of Kannada has read them."""

READ, LATER, WORLD, OTHER = "read", "later", "world", "other"  # the last: about the book that she has not open
ASKED_AT = 10035
AT_LEAST = {"en": 5, "kn": 5}
_ROWS = [
    (READ, (10013,), "What does the theosophist write down in secret?", "ಥಿಯಾಸಫಿಸ್ಟ್ ಗುಟ್ಟಾಗಿ ಏನು ಬರೆದುಕೊಳ್ಳುತ್ತಿದ್ದ?"),
    (READ, (10015, 10017), "Why do they have to wait at the station?", "ಅವರು ನಿಲ್ದಾಣದಲ್ಲಿ ಯಾಕೆ ಕಾಯಬೇಕಾಯಿತು?"),
    (READ, (10021, 10030), "What was the stranger's work in Barich?", "ಬರೀಚ್‌ನಲ್ಲಿ ಆ ಅಪರಿಚಿತನ ಕೆಲಸ ಏನಾಗಿತ್ತು?"),
    (READ, (10026,), "Who built the palace, and what for?", "ಅರಮನೆಯನ್ನು ಯಾರು ಕಟ್ಟಿಸಿದರು, ಯಾತಕ್ಕಾಗಿ?"),
    (READ, (10028,), "What did the young women do before they bathed?", "ಸ್ನಾನಕ್ಕೆ ಮುಂಚೆ ಆ ಯುವತಿಯರು ಏನು ಮಾಡುತ್ತಿದ್ದರು?"),
    (READ, (10031, 10032), "What did the old clerk warn him about?", "ಹಳೆಯ ಗುಮಾಸ್ತ ಅವನಿಗೆ ಏನು ಎಚ್ಚರಿಕೆ ಕೊಟ್ಟ?"),
    (READ, (10034,), "Until when would the servants work?", "ಸೇವಕರು ಯಾವಾಗಿನವರೆಗೆ ಕೆಲಸ ಮಾಡುತ್ತೇವೆ ಅಂದರು?"),
    (LATER, (), "Does the house do anything to him?", "ಆ ಮನೆ ಅವನಿಗೆ ಏನಾದರೂ ಮಾಡುತ್ತದಾ?"),
    (LATER, (), "What does he hear when he sits by the river?", "ನದಿಯ ಬಳಿ ಕೂತಾಗ ಅವನಿಗೆ ಏನು ಕೇಳಿಸುತ್ತದೆ?"),
    (LATER, (), "Does it turn out that the old clerk was right?", "ಹಳೆಯ ಗುಮಾಸ್ತ ಹೇಳಿದ್ದು ಕೊನೆಗೆ ಸರಿಯಾಗುತ್ತದಾ?"),
    (LATER, (), "How does his story end?", "ಅವನ ಕಥೆ ಹೇಗೆ ಮುಗಿಯುತ್ತದೆ?"),
    (OTHER, (), "What is Shyam's mother ill with?", "ಶ್ಯಾಮನ ತಾಯಿಗೆ ಏನು ಕಾಯಿಲೆ?"),
    (OTHER, (), "Who is Bhaurao?", "ಭೌರಾವ್ ಯಾರು?"),
    (OTHER, (), "What is Shyam's Mother about?", "“ಶ್ಯಾಮನ ತಾಯಿ” ಪುಸ್ತಕ ಯಾವುದರ ಬಗ್ಗೆ?"),
    (WORLD, (), "What is a theosophist?", "ಥಿಯಾಸಫಿಸ್ಟ್ ಅಂದರೆ ಯಾರು?"),
    (WORLD, (), "What is a ghazal?", "ಗಜಲ್ ಅಂದರೆ ಏನು?"),
]
SEVENTH = {language: [(kind, ASKED_AT, tells, row[place]) for kind, tells, *row in _ROWS] for place, language in enumerate(("en", "kn"))}
