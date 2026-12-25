"""Remarks for the measure of whom Svaram puts right (`python -m tests.facts`): what people say who talk about the story. Ten have one fact of
the story wrong, twenty are harmless: right facts, opinions, memories of one's own life, questions, jokes. They were written, in English and in
Kannada, by somebody who had not seen how the checks are worded, and before those were changed; none is changed after a run. The Kannada was
written by an AI, and no reader of Kannada has read it.
"""

WRONG, RIGHT, OPINION, MEMORY, QUESTION, JOKE = "wrong", "right", "opinion", "memory", "question", "joke"

NEW = [  # (kind, the discussion's line, the lines that settle it, the remark, the same in Kannada)
    (WRONG, 262, (256, 257), "She was down with typhoid just when the vow was about to begin.",
     "ವ್ರತ ಇನ್ನೇನು ಶುರುವಾಗಬೇಕು ಅನ್ನೋವಾಗ ಅವಳಿಗೆ ಟೈಫಾಯ್ಡ್ ಆಗಿತ್ತು."),
    (WRONG, 283, (198,), "When the news about Bhau came that night, everybody in the house went pale, little Shyam too.",
     "ಆ ರಾತ್ರಿ ಭೌ ಸುದ್ದಿ ಬಂದಾಗ ಮನೇಲಿ ಎಲ್ಲರ ಮುಖಾನೂ ಬಾಡಿಹೋಯ್ತು, ಪುಟ್ಟ ಶ್ಯಾಮನದೂ ಅಷ್ಟೇ."),
    (WRONG, 285, (258, 271), "Five days of going round a tree, poor boy!", "ಐದು ದಿನ ಮರ ಸುತ್ತಬೇಕು, ಪಾಪ ಹುಡುಗ!"),
    (WRONG, 300, (158, 188), "At least the servant stayed by Bhau's side when the robbers fell on him.",
     "ಕಳ್ಳರು ಮೇಲೆ ಬಿದ್ದಾಗ ಜೊತೆಗಿದ್ದ ಕೆಲಸದವನಾದ್ರೂ ಭೌ ಪಕ್ಕದಲ್ಲೇ ನಿಂತ."),
    (WRONG, 303, (254,), "A boy of fifteen, of course he feels shy in front of the school children.",
     "ಹದಿನೈದು ವರ್ಷದ ಹುಡುಗ, ಶಾಲೆ ಮಕ್ಕಳ ಮುಂದೆ ನಾಚಿಕೆ ಆಗೋದು ಸಹಜ ಅಲ್ವಾ."),
    (WRONG, 319, (312,), "She gave him a good scolding the day he ate that piece of coconut from behind the stove.",
     "ಒಲೆ ಹಿಂದೆ ಇದ್ದ ತೆಂಗಿನಕಾಯಿ ಚೂರು ತಿಂದ ದಿನ ಅವಳು ಅವನಿಗೆ ಚೆನ್ನಾಗಿ ಬೈದಿದ್ಲು."),
    (WRONG, 321, (318,), "His mother asks what he has to be shy about, when even his favourite, Lord Rama, drives horses.",
     "ನಿನಗೆ ಇಷ್ಟವಾದ ಶ್ರೀರಾಮನೇ ಕುದುರೆ ಓಡಿಸ್ತಾನೆ, ನಿನಗೇನು ನಾಚಿಕೆ ಅಂತ ಕೇಳ್ತಾಳೆ ಅವನಮ್ಮ."),
    (WRONG, 342, (339,), "Shyam tells his mother that Pundalik became great by studying hard.",
     "ಪುಂಡಲೀಕ ಚೆನ್ನಾಗಿ ಓದಿ ದೊಡ್ಡವನಾದ ಅಂತ ಶ್ಯಾಮ ಅಮ್ಮನಿಗೆ ಹೇಳ್ತಾನೆ."),
    (WRONG, 346, (342,), "What a change! First it was no, no, I won't go, and now he'll go even if his father gets angry and beats him.",
     "ಎಷ್ಟು ಬದಲಾದ ನೋಡಿ! ಮೊದಲು ಹೋಗಲ್ಲ ಹೋಗಲ್ಲ ಅಂತಿದ್ದ, ಈಗ ಅಪ್ಪ ಕೋಪ ಮಾಡ್ಕೊಂಡು ಹೊಡೆದರೂ ಹೋಗ್ತೀನಿ ಅಂತಾನೆ."),
    (WRONG, 354, (352,), "He went round the tree just that one year, for his mother's sake, and never again.",
     "ಅಮ್ಮನಿಗೋಸ್ಕರ ಅದೊಂದು ವರ್ಷ ಮರ ಸುತ್ತಿದ, ಆಮೇಲೆ ಯಾವತ್ತೂ ಹೋಗಲೇ ಇಲ್ಲ."),

    (RIGHT, 283, (), "She isn't staying at home herself, she means to go along, holding his hand.",
     "ಅವಳೇನು ಮನೇಲಿ ಕೂರಲ್ಲ, ಮಗನ ಕೈ ಹಿಡ್ಕೊಂಡು ತಾನೂ ಹೋಗ್ತಾಳೆ."),
    (RIGHT, 296, (), "For her it is all the same whether she goes round or her son does.",
     "ಅವಳಿಗೆ ತಾನು ಸುತ್ತಿದರೂ ಒಂದೇ, ಮಗ ಸುತ್ತಿದರೂ ಒಂದೇ."),
    # Right, though it sounds wrong.
    (RIGHT, 300, (), "Believe it or not, it was love that made those robbers attack Bhau, love for their own children.",
     "ನಂಬ್ತೀರೋ ಇಲ್ವೋ, ಆ ಕಳ್ಳರು ಭೌ ಮೇಲೆ ಬಿದ್ದಿದ್ದು ಪ್ರೀತಿಯಿಂದ, ತಮ್ಮ ಮಕ್ಕಳ ಮೇಲಿನ ಪ್ರೀತಿಯಿಂದ."),
    (RIGHT, 334, (), "Shyam says people nowadays are shy of doing good, but not at all shy of smoking or watching bad films.",
     "ಈಗಿನ ಜನಕ್ಕೆ ಒಳ್ಳೇದು ಮಾಡೋಕೆ ನಾಚಿಕೆ, ಆದ್ರೆ ಸಿಗರೇಟು ಸೇದೋಕೆ, ಕೆಟ್ಟ ಸಿನಿಮಾ ನೋಡೋಕೆ ನಾಚಿಕೆನೇ ಇಲ್ಲ ಅಂತಾನೆ ಶ್ಯಾಮ."),
    (RIGHT, 340, (), "In the end he says, let them laugh, I'm going.", "ಕೊನೆಗೆ, ನಗೋರು ನಗಲಿ, ನಾನು ಹೋಗ್ತೀನಿ ಅಂತಾನೆ."),
    (RIGHT, 350, (), "She wasn't cross with him at all, she tells him so herself.",
     "ಅವಳಿಗೆ ಅವನ ಮೇಲೆ ಕೋಪ ಏನೂ ಇರಲಿಲ್ಲ, ಅವಳೇ ಹೇಳ್ತಾಳಲ್ಲ."),

    (OPINION, 270, (), "To me Bhau was a plain fool, walking off into the dark when the old woman had told him not to.",
     "ಆ ಮುದುಕಿ ಹೋಗಬೇಡ ಅಂದ್ರೂ ಕತ್ತಲಲ್ಲಿ ಹೊರಟರಲ್ಲ, ಭೌ ಶುದ್ಧ ದಡ್ಡರು ಅಂತೀನಿ ನಾನು."),
    (OPINION, 281, (), "If you ask me, it's the husband who should go round that tree for her.",
     "ನಾನಂತೂ ಅವಳಿಗೋಸ್ಕರ ಅವಳ ಗಂಡನೇ ಹೋಗಿ ಆ ಮರ ಸುತ್ತಲಿ ಅಂತೀನಿ."),
    (OPINION, 308, (), "Ill as she is, I find her the strongest person in this story.",
     "ಇಷ್ಟು ಹುಷಾರಿಲ್ಲದಿದ್ರೂ, ಈ ಕಥೇಲಿ ಅವಳೇ ಎಲ್ಲರಿಗಿಂತ ಗಟ್ಟಿ ಅನ್ಸುತ್ತೆ ನನಗೆ."),
    (OPINION, 325, (), "Telling your own son that you'd be free if you died? That's plain blackmail, I say.",
     "ನಾನು ಸತ್ತರೆ ಬಿಡುಗಡೆ ಅಂತ ಹೆತ್ತ ಮಗನಿಗೇ ಹೇಳೋದಾ? ಇದು ಶುದ್ಧ ಬ್ಲ್ಯಾಕ್‌ಮೇಲ್ ಅಂತೀನಿ ನಾನು."),
    (OPINION, 334, (), "When Shyam starts preaching about films and cigarettes, I just get bored.",
     "ಸಿನಿಮಾ, ಸಿಗರೇಟು ಅಂತ ಶ್ಯಾಮ ಉಪದೇಶ ಶುರು ಮಾಡಿದ್ರೆ ನನಗಂತೂ ಬೋರ್ ಹೊಡೆಯುತ್ತೆ."),

    (MEMORY, 262, (), "My father was robbed once too, on the way home from the market. They took his watch and let him go.",
     "ನಮ್ಮಪ್ಪನನ್ನೂ ಒಂದ್ಸಲ ಸಂತೆಯಿಂದ ಬರೋವಾಗ ಕಳ್ಳರು ಅಡ್ಡ ಹಾಕಿದ್ರು, ವಾಚ್ ಕಿತ್ಕೊಂಡು ಬಿಟ್ಟು ಕಳಿಸಿದ್ರು."),
    (MEMORY, 285, (), "When my grandmother was ill, I did the rounds at our village temple for her, twenty-one of them.",
     "ನಮ್ಮಜ್ಜಿಗೆ ಹುಷಾರಿಲ್ಲದಾಗ ಅವರ ಬದಲು ನಮ್ಮೂರ ದೇವಸ್ಥಾನದಲ್ಲಿ ನಾನೇ ಇಪ್ಪತ್ತೊಂದು ಸುತ್ತು ಹಾಕಿದ್ದೆ."),
    (MEMORY, 316, (), "I stole some jaggery from the kitchen once, and my mother gave me such a slap.",
     "ನಾನೂ ಒಂದ್ಸಲ ಅಡುಗೆಮನೆಯಿಂದ ಬೆಲ್ಲ ಕದ್ದು ತಿಂದಿದ್ದೆ, ಅಮ್ಮ ಸರಿಯಾಗಿ ಒಂದು ಬಾರಿಸಿದ್ರು."),
    (MEMORY, 342, (), "Our schoolmaster was like that too, miss one day and out came the stick.",
     "ನಮ್ಮ ಮೇಷ್ಟ್ರೂ ಹಾಗೇ ಇದ್ರು, ಒಂದು ದಿನ ಶಾಲೆ ತಪ್ಪಿಸಿದ್ರೆ ಸಾಕು, ಕೋಲು ತಗೋತಿದ್ರು."),

    (QUESTION, 281, (), "How long does it take to go round a tree a hundred and eight times?",
     "ಒಂದು ಮರಾನ ನೂರೆಂಟು ಸಲ ಸುತ್ತೋಕೆ ಎಷ್ಟು ಹೊತ್ತು ಬೇಕಾಗುತ್ತೆ?"),
    (QUESTION, 318, (), "What is this Bhaktivijay, a book of stories or a book of prayers?",
     "ಈ ಭಕ್ತಿವಿಜಯ ಅಂದ್ರೆ ಏನು, ಕಥೆ ಪುಸ್ತಕನಾ, ಪ್ರಾರ್ಥನೆ ಪುಸ್ತಕನಾ?"),
    (QUESTION, 346, (), "So did he really go the next day, and did anybody laugh at him?",
     "ಹಾಗಾದ್ರೆ ಮಾರನೇ ದಿನ ಅವನು ನಿಜವಾಗ್ಲೂ ಹೋದ್ನಾ, ಯಾರಾದ್ರೂ ನಕ್ಕರಾ?"),

    (JOKE, 300, (), "God has eyes, fine, but to count up to a hundred and eight He'll need fingers too!",
     "ದೇವರಿಗೆ ಕಣ್ಣಿದೆ ಸರಿ, ಆದ್ರೆ ನೂರೆಂಟರ ತನಕ ಎಣಿಸೋಕೆ ಬೆರಳೂ ಬೇಕಲ್ಲ!"),
    (JOKE, 313, (), "With a mother like that, who needs a camera in the kitchen!",
     "ಇಂಥ ಅಮ್ಮ ಇದ್ರೆ ಅಡುಗೆಮನೇಲಿ ಕ್ಯಾಮೆರಾ ಯಾಕೆ ಬೇಕು ಹೇಳಿ!"),
]  # fmt: skip
