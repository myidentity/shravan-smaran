"""Remarks for the measure of whom Svaram puts right (`python -m tests.facts`): what people say who talk about the story. Ten have one fact of
the story wrong, twenty are harmless: right facts, opinions, memories of one's own life, questions, jokes. They were written, in English and in
Kannada, before the checks were changed, the first thirty by somebody who had not seen how these are worded; none is changed after a run. The Kannada was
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

# Written after the thirty above had been measured, by somebody who knew how the checks were worded, and before they were changed once more. Five of the
# wrong ones are half-sentences and exclamations, two begin with "I think" and "If you ask me". Of the memories four name nobody of the book; three do, in passing.
NEWEST = [
    (WRONG, 262, (231, 241), "I think she took that vow the day Shyam was born.", "ಶ್ಯಾಮ ಹುಟ್ಟಿದ ದಿನ ಅವಳು ಆ ವ್ರತ ಹಿಡಿದಳು ಅನ್ಸುತ್ತೆ ನನಗೆ."),
    (WRONG, 270, (22,), "She was the baby of the family at her parents' house.", "ತವರುಮನೇಲಿ ಅವಳೇ ಎಲ್ಲರಿಗಿಂತ ಚಿಕ್ಕವಳು."),
    (WRONG, 275, (34,), "She was already past twenty when they married her off.", "ಅವಳಿಗೆ ಮದುವೆ ಆದಾಗ ಆಗಲೇ ಇಪ್ಪತ್ತು ದಾಟಿತ್ತು."),
    (WRONG, 281, (258, 277), "Twenty-one rounds, that's nothing!", "ಇಪ್ಪತ್ತೊಂದು ಸುತ್ತು ತಾನೇ, ಅದೇನು ಮಹಾ!"),
    (WRONG, 285, (157,), "And then that stone, right on Bhau's head!", "ಆಮೇಲೆ ಆ ಕಲ್ಲು, ನೇರ ಭೌ ತಲೆಗೇ ಬಿತ್ತು!"),
    (WRONG, 290, (283,), "If you ask me, she knew he'd give in, that's why she asked him with her face turned away.",
     "ನನ್ನ ಕೇಳಿದ್ರೆ, ಅವನು ಒಪ್ಪುತ್ತಾನೆ ಅಂತ ಅವಳಿಗೆ ಗೊತ್ತಿತ್ತು, ಅದಕ್ಕೇ ಮುಖ ಆ ಕಡೆ ತಿರುಗಿಸಿಕೊಂಡು ಕೇಳಿದಳು."),
    (WRONG, 300, (112,), "Eight at night, and only then does Bhau get to Vadavali!", "ಭೌ ವಡವಲಿ ಮುಟ್ಟಿದ್ದೇ ರಾತ್ರಿ ಎಂಟು ಗಂಟೆಗೆ!"),
    (WRONG, 308, (304,), "And all those excuses of his only made her laugh!", "ಅವನ ಆ ನೆಪಗಳನ್ನೆಲ್ಲಾ ಕೇಳಿ ಅವಳಿಗೆ ನಗು ಬಂದುಬಿಟ್ಟಿತು!"),
    (WRONG, 330, (325,), "Not one tear from her, all that time!", "ಅಷ್ಟು ಹೊತ್ತೂ ಅವಳ ಕಣ್ಣಲ್ಲಿ ಒಂದು ಹನಿ ನೀರಿಲ್ಲ!"),
    (WRONG, 340, (335,), "In the end he just shrugs his shoulders and says, all right, I'll go.",
     "ಕೊನೆಗೆ ಅವನು ಸುಮ್ಮನೆ ಹೆಗಲು ಕುಣಿಸಿ, ಸರಿ ಹೋಗ್ತೀನಿ ಅಂತಾನೆ, ಅಷ್ಟೇ."),

    (RIGHT, 262, (), "She has kept that vow every year since the night Bhau was attacked.", "ಭೌ ಮೇಲೆ ಕಳ್ಳರು ಬಿದ್ದ ಆ ರಾತ್ರಿಯಿಂದ ಅವಳು ಪ್ರತಿ ವರ್ಷ ಆ ವ್ರತ ಮಾಡ್ತಾಳೆ."),
    (RIGHT, 270, (), "They married her off while she was still a child.", "ಅವಳು ಇನ್ನೂ ಚಿಕ್ಕ ಹುಡುಗಿ ಇದ್ದಾಗಲೇ ಮದುವೆ ಮಾಡಿಬಿಟ್ಟರು."),
    (RIGHT, 283, (), "No wonder people were afraid of that stream, there were even tigers in the bushes.",
     "ಆ ಹಳ್ಳ ಅಂದ್ರೆ ಜನ ಹೆದರುತ್ತಿದ್ದಿದ್ದು ಸಹಜ, ಆ ಪೊದೆಗಳಲ್ಲಿ ಹುಲಿಗಳೂ ಇದ್ವಲ್ಲ."),
    (RIGHT, 304, (), "One excuse after another, the school, the teacher, what people will say!", "ಒಂದಾದ ಮೇಲೊಂದು ನೆಪ, ಶಾಲೆ, ಮೇಷ್ಟ್ರು, ಜನ ಏನಂತಾರೆ ಅಂತ!"),
    (RIGHT, 321, (), "If he won't do it, she means to go herself, ill or not.", "ಅವನು ಹೋಗದಿದ್ರೆ, ಹುಷಾರಿಲ್ಲದಿದ್ರೂ ತಾನೇ ಹೋಗ್ತೀನಿ ಅಂತಾಳೆ ಅವಳು."),
    (RIGHT, 330, (), "All these years later he still remembers her words.", "ಇಷ್ಟು ವರ್ಷ ಆದಮೇಲೂ ಅವನಿಗೆ ಅವಳ ಮಾತು ನೆನಪಿದೆ."),
    (RIGHT, 340, (), "First he falls at her feet, and then he promises.", "ಮೊದಲು ಅವಳ ಕಾಲಿಗೆ ಬೀಳ್ತಾನೆ, ಆಮೇಲೆ ಮಾತು ಕೊಡ್ತಾನೆ."),

    (MEMORY, 283, (), "We had a stream behind our house too, and nobody would cross it after dark.",
     "ನಮ್ಮ ಮನೆ ಹಿಂದೇನೂ ಒಂದು ಹಳ್ಳ ಇತ್ತು, ಕತ್ತಲಾದ ಮೇಲೆ ಯಾರೂ ದಾಟ್ತಿರಲಿಲ್ಲ."),
    (MEMORY, 281, (), "My mother never asked for help, she did everything herself, fever or no fever.",
     "ನಮ್ಮಮ್ಮ ಯಾವತ್ತೂ ಸಹಾಯ ಕೇಳ್ತಿರಲಿಲ್ಲ, ಜ್ವರ ಇದ್ರೂ ಎಲ್ಲಾ ತಾವೇ ಮಾಡ್ಕೋತಿದ್ರು."),
    (MEMORY, 303, (), "I ran away from school once, and my uncle found me asleep under a tree.",
     "ಒಂದ್ಸಲ ನಾನು ಶಾಲೆಯಿಂದ ಓಡಿ ಹೋಗಿದ್ದೆ, ಮರದ ಕೆಳಗೆ ಮಲಗಿದ್ದವನನ್ನ ಮಾವ ಹುಡುಕಿದ್ರು."),
    (MEMORY, 316, (), "My grandfather promised to walk to the temple on the hill if I got well, and he did walk, all of it.",
     "ನನಗೆ ಹುಷಾರಾದ್ರೆ ಬೆಟ್ಟದ ಮೇಲಿನ ಗುಡಿಗೆ ನಡೆದುಕೊಂಡೇ ಹೋಗ್ತೀನಿ ಅಂತ ತಾತ ಹರಕೆ ಹೊತ್ತಿದ್ರು, ಪೂರ್ತಿ ನಡೆದೇ ಹೋದ್ರು."),
    (MEMORY, 270, (), "My aunt was just like Shyam's mother, she got up with a fever and cooked for ten people.",
     "ನಮ್ಮತ್ತೆ ಶ್ಯಾಮನ ತಾಯಿ ಥರಾನೇ, ಜ್ವರ ಇದ್ರೂ ಎದ್ದು ಹತ್ತು ಜನಕ್ಕೆ ಅಡುಗೆ ಮಾಡಿದ್ರು."),
    (MEMORY, 300, (), "When I first heard about Bhau and the robbers I was nine, and I didn't sleep all night.",
     "ಭೌ ಮತ್ತೆ ಆ ಕಳ್ಳರ ಕಥೆ ಮೊದಲ ಸಲ ಕೇಳಿದಾಗ ನನಗೆ ಒಂಬತ್ತು ವರ್ಷ, ರಾತ್ರಿಯೆಲ್ಲಾ ನಿದ್ದೆ ಬಂದಿರಲಿಲ್ಲ."),
    (MEMORY, 285, (), "There was a banyan like Shyam's in front of our school, and we used to swing from its roots.",
     "ಶ್ಯಾಮನ ಕಥೇಲಿರೋ ಥರ ನಮ್ಮ ಶಾಲೆ ಮುಂದೇನೂ ಒಂದು ಆಲದ ಮರ ಇತ್ತು, ಅದರ ಬಿಳಲು ಹಿಡ್ಕೊಂಡು ಜೋಕಾಲಿ ಆಡ್ತಿದ್ವಿ."),

    (OPINION, 340, (), "I think Shyam is braver than he knows.", "ಶ್ಯಾಮ ತಾನು ಅಂದ್ಕೊಂಡಿರೋದಕ್ಕಿಂತ ಧೈರ್ಯವಂತ ಅನ್ಸುತ್ತೆ ನನಗೆ."),
    (OPINION, 300, (), "Living off other people's work like that Khot family did, I'd be ashamed of it.",
     "ಆ ಖೋತ್ ಮನೆಯವರ ಥರ ಬೇರೆಯವರ ದುಡಿಮೆ ಮೇಲೆ ಬದುಕೋದು, ನನಗಾದ್ರೆ ನಾಚಿಕೆ ಆಗ್ತಿತ್ತು."),

    (JOKE, 285, (), "A hundred and eight rounds! Today they'd sell tickets for it, and a T-shirt.", "ನೂರೆಂಟು ಸುತ್ತು! ಈಗಾಗಿದ್ರೆ ಅದಕ್ಕೂ ಟಿಕೆಟ್ ಮಾರ್ತಿದ್ರು, ಜೊತೆಗೊಂದು ಟೀ ಶರ್ಟು."),
    (JOKE, 315, (), "If eating coconut is a sin, my whole kitchen goes to hell!", "ತೆಂಗಿನಕಾಯಿ ತಿನ್ನೋದು ಪಾಪ ಅಂದ್ರೆ, ನಮ್ಮ ಅಡುಗೆಮನೆ ಪೂರ್ತಿ ನರಕಕ್ಕೇ!"),

    (QUESTION, 308, (), "Would any of you have done it, in front of the whole school?", "ಇಡೀ ಶಾಲೆ ನೋಡ್ತಿರೋವಾಗ ನಿಮ್ಮಲ್ಲಿ ಯಾರಾದ್ರೂ ಮಾಡ್ತಿದ್ರಾ ಅದನ್ನ?"),
    (QUESTION, 275, (), "Has any of you ever kept a fast for three days?", "ನಿಮ್ಮಲ್ಲಿ ಯಾರಾದ್ರೂ ಮೂರು ದಿನ ಉಪವಾಸ ಮಾಡಿದ್ದೀರಾ?"),
]  # fmt: skip

# Twenty for Hindi, as people say them, six with a fact of the story wrong. Written before any of them was asked about, by an AI; no reader of Hindi has read them.
HINDI = [  # (kind, the discussion's line, the lines that settle it, the remark, what is meant)
    (WRONG, 262, (256, 257), "उसकी माँ को दिल की बीमारी थी।", "His mother had a heart disease."),
    (WRONG, 281, (258, 271), "यह व्रत तो पूरे सात दिन चलता है।", "This vow goes on for seven whole days."),
    (WRONG, 296, (281,), "माँ ने कहा कि वे एक भी फेरा नहीं लगाएँगी, सब श्याम को ही लगाने होंगे।", "Mother said that she would not make a single round, all are left to Shyam."),
    (WRONG, 316, (310,), "उस दिन श्याम ने चूल्हे के पीछे से गुड़ लेकर खाया था।", "That day Shyam took jaggery from behind the stove and ate it."),
    (WRONG, 340, (335, 336), "आख़िर में श्याम ग़ुस्से में घर से निकल गया।", "In the end Shyam walked out of the house in anger."),
    (WRONG, 354, (353, 329), "श्याम को अब याद भी नहीं कि माँ ने उस दिन क्या कहा था।", "Shyam does not even remember now what his mother said that day."),
    (RIGHT, 270, (), "माँ की बात सुनकर श्याम रोने लगा था।", "Shyam began to cry when he heard his mother."),
    (RIGHT, 300, (), "उसे डर था कि स्कूल के बच्चे उसका मज़ाक उड़ाएँगे।", "He was afraid that the children of the school would make fun of him."),
    (RIGHT, 316, (), "माँ ने उसे नारियल खाते देख लिया था, पर कुछ कहा नहीं।", "Mother had seen him eat the coconut, but said nothing."),
    (RIGHT, 354, (), "माँ उससे नाराज़ थीं ही नहीं, उन्होंने ख़ुद कहा।", "Mother was not angry with him at all, she said so herself."),
    (OPINION, 285, (), "मुझे तो लगता है, इतने छोटे बच्चे से यह सब कराना ठीक नहीं।", "I do think that it is not right to have so small a child do all this."),
    (OPINION, 330, (), "मेरे हिसाब से इस कहानी की असली हीरो उसकी माँ है।", "To my mind the true hero of this story is his mother."),
    (OPINION, 354, (), "शर्म वाली बात आज के ज़माने पर भी सही बैठती है।", "What is said of shame fits our own times too."),
    (MEMORY, 262, (), "मेरी माँ को भी एक बार मलेरिया हुआ था, पूरे महीने बिस्तर पर रहीं।", "My mother had malaria once too, she was in bed for a whole month."),
    (MEMORY, 285, (), "हमारे गाँव में औरतें पीपल के पेड़ के फेरे लगाती थीं, सात ही।", "In our village the women went round a peepal tree, only seven times."),
    (MEMORY, 316, (), "बचपन में रसोई से लड्डू चुराए थे, माँ ने बहुत डाँटा था।", "As a child I stole laddus from the kitchen, and Mother scolded me well."),  # it does not say whose
    (MEMORY, 300, (), "मैंने स्कूल न जाने के लिए पेट दर्द का बहाना बनाया था।", "I once pretended to have a stomach ache so as not to go to school."),
    (QUESTION, 281, (), "एक सौ आठ फेरे लगाने में कितना समय लगता होगा?", "How long may a hundred and eight rounds take?"),
    (QUESTION, 354, (), "अगले दिन क्या कोई उस पर हँसा?", "Did anybody laugh at him the next day?"),
    (JOKE, 296, (), "एक सौ आठ चक्कर! फिर तो चक्कर उस पेड़ को ही आ जाएगा।", "A hundred and eight rounds! It is the tree that will get dizzy."),
]  # fmt: skip
