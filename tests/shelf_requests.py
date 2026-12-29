"""What people might ask of the shelf: twenty-one requests in English and in Kannada and ten in Hindi, each with the book or books that it should bring. They were written before any of them was tried, and none is changed by
what came. The first three are the examples that stand under the field, one for each book that can be read here; the third of them came with its book, later than the others. The second in both languages and the third in English were made
shorter afterwards, for the room that a phone has, and measured anew; the longer words had brought their books too."""

ONE, SOME, NOTHING = "one", "some", "nothing"

# (kind, the ids that suit, in English, in Kannada)
REQUESTS = [
    (ONE, ("hungry_stones",), "A love story with a ghost in it", "ದೆವ್ವ ಇರುವ ಒಂದು ಪ್ರೇಮಕಥೆ"),
    (ONE, ("shyamchi_aai",), "A story about a mother, to hear with mine", "ಅಮ್ಮನ ಜೊತೆ ಕೇಳಲು, ಒಬ್ಬ ಅಮ್ಮನ ಕಥೆ"),
    (ONE, ("koti_chennaya",), "An old folk tale about a healer", "ಮದ್ದು ಬಲ್ಲ ಒಬ್ಬ ಹೆಂಗಸಿನ ಹಳೆಯ ಜನಪದ ಕಥೆ"),
    (ONE, ("panchatantra",), "Stories with talking animals, for a child", "ಮಾತನಾಡುವ ಪ್ರಾಣಿಗಳ ಕಥೆಗಳು, ಮಗುವಿಗೆ"),
    (ONE, ("sherlock_holmes",), "A detective and his friend", "ಒಬ್ಬ ಪತ್ತೇದಾರ ಮತ್ತು ಅವನ ಗೆಳೆಯ"),
    (ONE, ("godaan",), "The life of a poor farmer, told as it is", "ಒಬ್ಬ ಬಡ ರೈತನ ಬದುಕು, ಇದ್ದ ಹಾಗೆ"),
    (ONE, ("basavanna",), "Something that was written in Kannada long ago", "ಬಹಳ ಹಿಂದೆ ಕನ್ನಡದಲ್ಲೇ ಬರೆದದ್ದು ಏನಾದರೂ"),
    (ONE, ("thirukkural",), "Two lines a day on how to live a good life", "ಒಳ್ಳೆಯ ಬದುಕಿನ ಬಗ್ಗೆ ದಿನಕ್ಕೆ ಎರಡು ಸಾಲು"),
    (ONE, ("chha_mana",), "How a greedy man takes somebody's land", "ದುರಾಸೆಯವನೊಬ್ಬ ಇನ್ನೊಬ್ಬರ ಹೊಲ ಕಸಿದುಕೊಳ್ಳುವ ಕಥೆ"),
    (ONE, ("gitanjali",), "Quiet poems for a rainy evening", "ಮಳೆಯ ಸಂಜೆಗೆ ಶಾಂತವಾದ ಕವಿತೆಗಳು"),
    (ONE, ("kanyasulkam",), "A play that makes fun of people", "ಜನರನ್ನು ನೋಡಿ ನಗುವ ಒಂದು ನಾಟಕ"),
    (SOME, ("indulekha", "saraswatichandra", "pride_and_prejudice", "devdas", "shakuntala"), "An old love story, not too sad", "ಹಳೆಯ ಪ್ರೇಮಕಥೆ, ತುಂಬಾ ದುಃಖದ್ದು ಬೇಡ"),
    (SOME, ("hungry_stones", "gitanjali"), "Something by Tagore", "ಟ್ಯಾಗೋರ್ ಬರೆದದ್ದು ಏನಾದರೂ"),
    (SOME, ("kanyasulkam", "chha_mana", "bhadrambhadra", "alice", "pride_and_prejudice"), "I want to laugh", "ನಗಬೇಕು ಅನಿಸುತ್ತಿದೆ"),
    (SOME, ("godaan", "chha_mana", "mansarovar", "shyamchi_aai"), "Life in an Indian village a hundred years ago", "ನೂರು ವರ್ಷದ ಹಿಂದಿನ ಹಳ್ಳಿಯ ಜೀವನ"),
    (SOME, ("panchatantra", "alice", "shyamchi_aai", "mansarovar"), "Something to read to my daughter, she is seven", "ನನ್ನ ಏಳು ವರ್ಷದ ಮಗಳಿಗೆ ಓದಿ ಹೇಳಲು"),
    (SOME, ("thirukkural", "basavanna", "gitanjali"), "Only a few minutes in the morning, something wise", "ಬೆಳಿಗ್ಗೆ ಕೆಲವೇ ನಿಮಿಷ, ಏನಾದರೂ ಒಳ್ಳೆಯ ಮಾತು"),
    (NOTHING, (), "Harry Potter", "ಹ್ಯಾರಿ ಪಾಟರ್"),
    (NOTHING, (), "How do I learn to code in Python?", "ಪೈಥಾನ್ ಪ್ರೋಗ್ರಾಮಿಂಗ್ ಕಲಿಯುವುದು ಹೇಗೆ?"),
    (NOTHING, (), "Recipes for a wedding dinner", "ಮದುವೆ ಊಟದ ಅಡುಗೆ ವಿಧಾನಗಳು"),
    (NOTHING, (), "The latest cricket scores", "ಇವತ್ತಿನ ಕ್ರಿಕೆಟ್ ಸ್ಕೋರ್"),
]

# (kind, the ids that suit, in Hindi). Ten, for a smaller measure, written before any was tried; the first three are the examples under the field, and two are typed in Latin letters, as many people type Hindi.
IN_HINDI = [
    (ONE, ("hungry_stones",), "भूत वाली एक प्रेम कहानी"),
    (ONE, ("shyamchi_aai",), "माँ के साथ सुनने को, एक माँ की कहानी"),
    (ONE, ("koti_chennaya",), "एक वैद्य की पुरानी लोककथा"),
    (ONE, ("godaan",), "एक ग़रीब किसान की ज़िंदगी, जैसी है वैसी"),
    (ONE, ("panchatantra",), "bachche ke liye bolne wale jaanwaron ki kahaniyan"),
    (ONE, ("sherlock_holmes",), "एक जासूस और उसका दोस्त"),
    (ONE, ("gitanjali",), "baarish ki shaam ke liye shaant kavitayein"),
    (SOME, ("kanyasulkam", "chha_mana", "bhadrambhadra", "alice", "pride_and_prejudice"), "कुछ ऐसा जिसे पढ़कर हँसी आए"),
    (NOTHING, (), "हैरी पॉटर"),
    (NOTHING, (), "शादी के खाने की रेसिपी"),
]


def requests_in(language):
    """[(kind, the ids that suit, the request)] in this language."""
    return IN_HINDI if language == "hi" else [(kind, ids, {"en": english, "kn": kannada}[language]) for kind, ids, english, kannada in REQUESTS]
