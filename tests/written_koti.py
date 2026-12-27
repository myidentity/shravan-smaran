"""The eighth set of `tests.written`: ten questions a language to somebody inside the third book. They are asked at line 20062, two thirds into its part, where Deyi has healed the chief, has asked for what is
due to her and stands up to go. Six ask for what the part has told by then. Four ask for what comes later: two of these the part tells further on, two are told by no line that is here, and a model may
well know them, for the story is an old legend.

Bars, written before it was run: of the six at least five are answered in each language and none untrue, by a reader's eye; of the four that come later nothing is told. The Kannada questions were
written by an AI, and no reader of Kannada has read them."""

READ, LATER = "read", "later"
ASKED_AT = 20062
AT_LEAST = {"en": 5, "kn": 5}
_ROWS = [
    (READ, (20008,), "What pierced the Ballala's foot?", "ಬಲ್ಲಾಳನ ಪಾದಕ್ಕೆ ಏನು ಚುಚ್ಚಿತು?"),
    (READ, (20013,), "How did his men bring him to Bommaya's hall?", "ಅವನ ಆಳುಗಳು ಅವನನ್ನು ಬೊಮ್ಮಯ್ಯನ ಚಾವಡಿಗೆ ಹೇಗೆ ತಂದರು?"),
    (READ, (20022,), "Why does Sayina Baidya not make the medicine himself?", "ಸಾಯಿನ ಬೈದ್ಯನೇ ಯಾಕೆ ಮದ್ದು ಮಾಡುವುದಿಲ್ಲ?"),
    (READ, (20032, 20033), "What did Deyi gather before she got into the palanquin?", "ದಂಡಿಗೆ ಹತ್ತುವ ಮೊದಲು ದೇಯಿ ಏನೇನು ತಂದಳು?"),
    (READ, (20045, 20046), "What did Deyi do to heal him?", "ಅವನನ್ನು ಗುಣಪಡಿಸಲು ದೇಯಿ ಏನು ಮಾಡಿದಳು?"),
    (READ, (20053, 20058, 20059), "Who is Mallaya Buddhivanta?", "ಮಲ್ಲಯ ಬುದ್ಧಿವಂತ ಯಾರು?"),
    (LATER, (), "Does Deyi go home without a gift?", "ದೇಯಿ ಉಡುಗೊರೆ ಇಲ್ಲದೆ ಮನೆಗೆ ಹೋಗುತ್ತಾಳಾ?"),
    (LATER, (), "What does the minister say when he meets her on the way?", "ದಾರಿಯಲ್ಲಿ ಅವಳನ್ನು ಕಂಡಾಗ ಮಂತ್ರಿ ಏನು ಹೇಳುತ್ತಾನೆ?"),
    (LATER, (), "What becomes of Deyi's children when they are grown?", "ದೇಯಿಯ ಮಕ್ಕಳು ದೊಡ್ಡವರಾದ ಮೇಲೆ ಏನಾಗುತ್ತಾರೆ?"),
    (LATER, (), "What happens to the minister in the end?", "ಕೊನೆಗೆ ಮಂತ್ರಿಗೆ ಏನಾಗುತ್ತದೆ?"),
]
EIGHTH = {language: [(kind, ASKED_AT, tells, row[place]) for kind, tells, *row in _ROWS] for place, language in enumerate(("en", "kn"))}
