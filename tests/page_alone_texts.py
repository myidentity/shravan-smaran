"""What stands on the screens of somebody who reads alone: a book that is made of the first lines of the real one, questions and their answers."""

from tests.page_server import FIRST, a_night, the_night_after
from tests.page_texts import LONG_LINE

LINE = FIRST + 8
TEXTS = {
    "en": ["The Savitri vow was about to begin.", "My mother was ill with malaria.", "Malaria had been clinging to her constantly.",
           "In this vow, one must make 108 rounds of the banyan tree for three days.", "If my mother walked even a little, she would get dizzy.",
           "My mother called out, “Shyam”.", "I went to my mother and asked, “What is it, mother?”"],
    "kn": ["ಸಾವಿತ್ರಿ ವ್ರತವು ಪ್ರಾರಂಭವಾಗಲಿತ್ತು.", "ನನ್ನ ತಾಯಿ ಮಲೇರಿಯಾದಿಂದ ಬಳಲುತ್ತಿದ್ದಳು.", "ಮಲೇರಿಯಾ ಅವಳನ್ನು ನಿರಂತರವಾಗಿ ಕಾಡುತ್ತಿತ್ತು.",
           "ಈ ವ್ರತದಲ್ಲಿ ಮೂರು ದಿನಗಳ ಕಾಲ ಆ ವಟವೃಕ್ಷಕ್ಕೆ 108 ಪ್ರದಕ್ಷಿಣೆಗಳನ್ನು ಹಾಕಬೇಕಾಗುತ್ತದೆ.", "ತಾಯಿ ಸ್ವಲ್ಪ ನಡೆದರೂ ತಲೆತಿರುಗಿ ಬೀಳುತ್ತಿದ್ದಳು.",
           "ತಾಯಿ ‘ಶ್ಯಾಮ್’ ಎಂದು ಕೂಗಿದಳು.", "ನಾನು ತಾಯಿಯ ಬಳಿಗೆ ಹೋಗಿ, ‘ಏನು ತಾಯಿ?’ ಎಂದು ಕೇಳಿದೆ."],
}  # fmt: skip
TEXTS_OF_TWO = {
    "en": ["Then what happened to your elder sister Akka’s wedding?", "Ram asked.",
           "Well then, listen, after much wandering around, a match was found at last.", "We all had to go from Palgad to Ratnagiri.",
           "I must have been six or seven years old then.", "Fifty to seventy-five people from the village and our household set out.",
           "The bullock carts reached Harnai port."],
    "kn": ["“ಹಾಗಾದರೆ ಅಕ್ಕನ ಮದುವೆಗೆ ಏನಾಯಿತು?”", "ರಾಮ ಕೇಳಿದನು.", "ಸರಿ, ಕೇಳು, ಬಹಳ ಅಲೆದಾಡಿದ ಮೇಲೆ ಕೊನೆಗೂ ಒಂದು ಸಂಬಂಧ ನಿಶ್ಚಯವಾಯಿತು.",
           "ನಾವು ಎಲ್ಲರೂ ಪಾಳಗಡ್‌ನಿಂದ ರತ್ನಾಗಿರಿಗೆ ಹೋಗಬೇಕಾಗಿತ್ತು.", "ನಾನು ಆಗ ಆರು-ಏಳು ವರ್ಷದವನಿದ್ದೆ.", "ಊರಿನ ಮತ್ತು ಮನೆಯ ಐವತ್ತರಿಂದ ಎಪ್ಪತ್ತೈದು ಜನರು ಹೊರಟರು.",
           "ಎತ್ತಿನ ಗಾಡಿಗಳು ಹರ್ಣೆ ಬಂದರನ್ನು ತಲುಪಿದವು."],
}  # fmt: skip
ALOUD = {"en": "What does Bayo mean?", "kn": "ಬಯೋ ಅಂದರೆ ಏನು?"}
ALOUD_ANSWER = {
    "en": "Bayo is a fond name. At her parents’ home people called Shyam’s mother that, because everybody loved her.",
    "kn": "ಬಯೋ ಎಂದರೆ ಪ್ರೀತಿಯ ಹೆಸರು. ತವರುಮನೆಯಲ್ಲಿ ಎಲ್ಲರೂ ಶ್ಯಾಮನ ತಾಯಿಯನ್ನು ಪ್ರೀತಿಯಿಂದ ಹಾಗೆ ಕರೆಯುತ್ತಿದ್ದರು.",
}
AHEAD = {"en": "Does Shyam’s mother get well?", "kn": "ಶ್ಯಾಮನ ತಾಯಿ ಹುಷಾರಾಗುತ್ತಾಳಾ?"}
HELD = {"en": "We haven’t come to that yet. Shall we read on, and find out together?", "kn": "ಕಥೆ ಇನ್ನೂ ಅಲ್ಲಿಗೆ ಬಂದಿಲ್ಲ. ಮುಂದೆ ಕೇಳುತ್ತಾ ಒಟ್ಟಿಗೆ ತಿಳಿಯೋಣವೇ?"}
TYPED = {"en": "What is his mother ill with?", "kn": "ಅವನ ತಾಯಿಗೆ ಏನು ಕಾಯಿಲೆ?"}
TYPED_ANSWER = {"en": "She has malaria, and it keeps coming back.", "kn": "ಅವಳಿಗೆ ಮಲೇರಿಯಾ. ಅದು ಮತ್ತೆ ಮತ್ತೆ ಬರುತ್ತಿದೆ."}


def a_book(long=False):
    """Six minutes on the screens. The sound itself stands still long enough for a picture."""
    texts = {}
    for code, lines in TEXTS.items():
        texts[code] = {FIRST + k: lines[k % len(lines)] for k in range(60)}
        if long:
            texts[code][LINE] = LONG_LINE[code]
    return a_night(lines=60, seconds_a_line=6.3, texts=texts, seconds=378)


def a_second():
    """Night Two after it: nine minutes on the screens, and ten in Kannada."""
    book = a_book()
    first = book["en"]["last"] + 1
    texts = {code: {first + k: lines[k % len(lines)] for k in range(60)} for code, lines in TEXTS_OF_TWO.items()}
    return the_night_after(book, lines=60, seconds_a_line=8.9, texts=texts, seconds=555)


def so_long(code, letters):
    """So many letters of the book's own words."""
    return (" ".join(TEXTS[code]) * 5)[:letters].strip()
