"""What the translating model is told of "Koti Chennaya" and of its Kannada; `book/prompts.py` puts it into the requests, as it does for the first book.

It says who is who as far as the first part goes and what a word means there, and nothing of what happens after it.
"""

THE_STORY = (
    "The book is Koti Chennaya by Panje Mangesha Rao, printed in Kannada in 1924: he tells an old story that is sung in the Tulu country, on the west coast of "
    "India. Long ago a chief treads on a thorn, and nobody can heal him, until a woman who knows medicine is brought to his house."
)

OF_THE_NIGHT = {
    1: " Who is who: the Ballala is the chief of Padumale, Perumalu by name; 'Ballala' is what such a chief is called. Bommaya and Ammanna tried to heal him "
    "first. Deyi is the healer, a woman, a widow since a short while and soon to bear a child; people call her Baiditi, which is what a woman of the healers' "
    "families is called, as a man of them is called Baidya. Sayina is her elder brother. Mallaya is the chief's minister; his title is Buddhivanta. Kinnidaru is "
    "Deyi's daughter. In the last rows Deyi's twin boys are born and named: Koti, and Chennaya."
}

KANNADA_TO_MIND = (
    "It is the Kannada of a storyteller of 1924: plain and quick, with short sentences and with pairs of words that sound alike. "
    "What somebody says is often spread over several rows: a row may hold only one cry or one question of it, and the row after it says who spoke. Such a row "
    "stays a row of its own. What is said stays in the speaker's own words and between quotation marks, never 'he said that ...': where the Kannada row has an "
    "opening mark “ or a closing mark ”, your row has it too, at the same words, and no other. "
    "Some long sentences are cut into two rows at a comma or a semicolon: such a row stays a part of a sentence, ends with the mark that the Kannada row ends "
    "with, and begins with a small letter where the sentence goes on. "
    "Kannada often leaves out who does a thing: work it out from the rows around it. Deyi is 'she', the Ballala is 'he'. "
    "“ಎಂದು” after a speech only says that it was said or thought. “ಅವ್ವಾ” is 'mother', said with respect to a woman who is not one's mother. "
    "Where the Kannada says a thing without decoration, so do you: add no word of explanation, no praise and no blame. What the minister shouts is rude, and "
    "stays exactly as rude as it is, no more and no less."
)

NOT_PLAIN = "A line over which a listener would stumble is wrong: say it anew as a storyteller would.\n"

# For the English only, as in the first book.
WORDS_FOR_ENGLISH = {
    "ಒಂದೊಂದು ಭಾಗವನ್ನು": "each part of the country had kings of its own, each of another house",
    "ಎಲಾ!": "'Hey!', an impatient cry",
    "ಬಿದ್ದವೊ ಇಲ್ಲವೊ": "hardly had these words left his mouth when ...",
    "ಯಾವುದೊಂದೂ ಇಲ್ಲದೆ": "he had none of these: no taste for food, no sleep in his bed, no cheer in his heart",
    "ಮಡಗಿ": "laid them in the palanquin: the herbs and the coconut",
    "ಬರವನ್ನೇ": "kept looking out for her",
    "ಉಳಿಸಿಕೊಡವ್ವಾ": "save it, mother!",
    "ಎನ್ನಿಸಿಬಿಡವ್ವಾ": "let it be said, mother!",
    "ಹೋಗತಕ್ಕದ್ದೇ": "'By all means, go!'",
    "ಮಾತು ಕೇಳಬೇಕು": "'I must have a word with him'",
    "ಅಬ್ಬ!": "a cry of scorn: 'Ugh!'",
    "ತುಳುರಾಜ್ಯದ": "of the Tulu country",
    "ಬಂಗರು ಮನೆಯವರು": "the house of the Bangas",
    "ಸೀಮೆಗೆ": "of one district",
    "ಪಟೇಲರು": "patels, the heads of villages today",
    "ಗುರಿಕಾರ": "a headman",
    "ನಾಲ್ಕಾರು ಮಂದಿ": "four or six of them",
    "ಅಧಿಕಾರಿ": "an officer over them",
    "ಇವನಿಗೆ ಬಲ್ಲಾಳ ಎಂದು": "he was called a Ballala",
    "ದಕ್ಷಿಣ ಕನ್ನಡ": "the district of South Kanara, as it was called when the book was printed",
    "ತಾಲೂಕಿನ": "of the taluk, a part of a district",
    "ಸಂಗಾತಿಯವರೊಡನೆ": "with his companions",
    "ಕಾಸರ್ಕನ": "of a kasarka, a bitter wild tree: 'a sharp kasarka thorn'",
    "ನರನರನೆ": "the pain shot up to his head",
    "ಎಂಬವ": "'close by, there is one called Budi Bommaya ...': he cannot finish",
    "ಬೂದಿ": "Budi is a part of the man's name, Budi Bommaya: it is not translated",
    "ಕಣ್ಣು ಕತ್ತಲೆ": "it grew dark before his eyes",
    "ಮಲೆಗೆ": "into the hill forest",
    "ಗಳ ಕಡಿದು": "cut poles",
    "ಚಟ್ಟೆಕಟ್ಟಿ": "tied them into a litter",
    "ಚಾವಡಿ": "the hall of a house, open in front, where guests are received",
    "ಮುಳ್ಳು ಕೀಳುವವರು": "those who draw out thorns came and looked: each row half says that they did what they could, and it did not help",
    "ಮಂತ್ರಮಾಡುವವರು": "those who say spells",
    "ಬಲ್ಲಾಯನ": "of the diviner: 'the diviner Bommaya made his offering'",
    "ಉರಿ ನೋವು": "the burning pain, the swelling and the red pus",
    "ಕಡ್ಡಿಯಂತೆ": "as thin as a stick",
    "ಮಾಗಣೆಯ": "of the villages around",
    "ಬೀಡಿಗೆ": "to the beedu, the great house of the chief: 'the chief's house'",
    "ಬೀಡಿನ": "of the chief's house",
    "ಬೀಡಿಗಾಗಿ": "on his way to the chief's house",
    "ಹಿಂದೆರಳು": "went back again, their eyes full of tears",
    "ಚಾಳೀಸು": "the weak sight that comes with age: 'his sight has gone with age'",
    "ಅಂತೆ": "so people say",
    "ತುಂಬಿದ ಬಸುರಿ": "she is heavy with child",
    "ಬಲ್ಲಳ": "knows: 'Deyi Baiditi knows the medicine' (not the title Ballala)",
    "ದಂಡಿಗೆ": "a palanquin",
    "ಬೋವಿಗಳ": "the bearers of the palanquin",
    "ಅವಶ್ಯವಿಲ್ಲದ ಭವಿಷ್ಯ": "a fate that I have not asked for has come to me",
    "ಉಟ್ಟ ಉಡಿಗೆ": "in the very clothes she had on",
    "ಏಳ್ಮಲೆ": "the Seven Hills; seven handfuls of leaves",
    "ಮೂರ್ಮಲೆ": "the Three Hills; three handfuls of herbs",
    "ಅಟ್ಟ ಹತ್ತಿ": "climbed up to the loft",
    "ಕಾಣಿಕೆ": "an offering to the gods",
    "ಹೇಚಿ": "shy and shrinking",
    "ಮಗ್ಗುಲಲ್ಲಿ": "beside his bed",
    "ಒಂದು ಜೀವ": "this one life of mine",
    "ಬಸುರಿಂದ": "from the womb: 'once I came from my mother's womb; today let it be said that I came from yours'",
    "ಮಾನ ಮಾಡುವೆ": "I will do you an honour that nobody has done",
    "ಮಾಣಿಸಿದಳು": "stilled it with spells, cooled it with the leaves",
    "ಗಳಿಗೆಯಿಂದ": "from hour to hour",
    "ಎದೆಯಲ್ಲಿ ಇದ್ದದ್ದು": "what had been in his chest came down to his waist: the pain goes down through the body and out of it",
    "ನಡುವಿನಲ್ಲಿ": "in his waist",
    "ಭೂಮಿಗೆ ಬಿತ್ತು": "fell to the ground",
    "ಮೊದಲಿನ ಬಲ್ಲಾಳ": "the Ballala he had been before",
    "ಹೊಟ್ಟೆ ಸುಡಹತ್ತಿತು": "began to burn with envy",
    "ಹೊಟ್ಟೆಕಿಚ್ಚು": "envy",
    "ಮೈತುಂಬಿದ್ದನ್ನು": "that he had filled out, and was stronger than before",
    "ಅಪ್ಪಣೆಯಾಗಲಿ": "let it be ordered",
    "ಹುಬ್ಬುಗಳನ್ನು": "raising his eyebrows",
    "ಅಳಿದ ಜೀವ": "'Those who were not here when a life already lost had to be saved: are they needed only now?'",
    "ಯಜಮಾನಿ ಹೆಂಗಸು": "the lady of the house",
    "ಜೀವದಾನ": "the gift of life; 'what honour have they done her for the gift of a life?'",
    "ಬೆನ್ನುಹಾಕಿ": "who was walking away with her back to the hall",
    "ಇಕೊ": "Here!",
    "ತಳಿಗೆ": "a tray",
    "ವೀಳ್ಯದ ಹರಿವಾಣ": "the tray of betel leaves",
    "ಎಣ್ಣೆ ಓಲೆ": "these are jewels for a woman: ear studs, petal earrings, earrings shaped like thorns, a nose ring with a green stone",
    "ಸಂತಯಿಸಿದನು": "comforted her",
    "ಇದಾಳೆ": "'there is my daughter, Kinnidaru: and for her?'",
    "ಕೈಹಿಡಿಸಿ": "gave her in marriage to Payya Baidya at Panja when she was seven",
    "ಅಯನಕ್ಕೆ": "at the Ayana, the day on which the sun turns",
    "ಪಟ್ಟೆಯ ಸೀರೆ": "a silk sari",
    "ಕುತ್ನಿಯ ರವಕೆ": "a satin blouse",
    "ಕಂಬುಳದ ಗದ್ದೆ": "the Kambula field, the wet field where buffaloes are raced",
    "ಹೆರಿಗೆ ಬೇನೆ": "the pains of childbirth",
    "ತೆವರಿಯ": "on the bank of the field",
    "ಕೆಂದಾಳೆ": "a palm that bears red coconuts",
    "ಹಿಂದೆ ಹೇಳಿದ": "of whom we have told",
    "ಅಡ್ಡವಾಗಿ": "right across the way, without moving",
    "ಬಿಲ್ಲರ ಹೆಣ್ಣೊ": "'A Billava woman?' (the community she is of)",
    "ರಕ್ತದ ಕೊಬ್ಬೊ": "'Is it the fat in her blood?'",
    "ದುಡ್ಡಿನ ಸೊಕ್ಕೊ": "'Is it the pride of money?'",
    "ಉಸ್ಸೆಂದು": "heaved a sigh",
    "ನಾನೇ ಉಣ್ಣುವೆ": "'I myself shall eat what I have done', that is, bear it",
    "ನೋಡಿಯಾರು": "'my children will see to it'",
    "ಬೇನೆಯ ಸುದ್ದಿ": "the news that her pains had come",
    "ಅರೆಯಲ್ಲಿ": "in a room",
    "ಅವಳಿಜವಳಿ": "twin",
    "ಸೂತಕದ": "the days after a birth in which a family keeps apart",
    "ನಾಮಕರಣ": "the giving of the names",
    "ಬದಿಕಲ್ಲು": "the stone that stands beside the god: 'Live as the stone beside the god Koteshvara of the south lives'",
    "ಉತ್ತರ ಚೆನ್ನಿಗ": "'Live as the stone beside the god Chenniga of the north lives'",
}
