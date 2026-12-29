"""What somebody may ask the shelf of clubs, and which clubs suit: ten requests a language, over the app's own four and six made-up clubs that stand in this test alone. `python -m tests.shelf --clubs`
sends them, once and paid. Written before any was tried, and changed by nobody since. The Kannada and the Hindi were read by no reader of either.
"""

from server.ours import OURS

SLOW, KANNADA, MOTHERS, OWN = (own.name for own in OURS)
SUNDAY, BUS, SCHOOL, FATHERS, PUNE, NIGHT = (
    "Sunday readers", "Readers on the last bus home", "Four from the old school", "ಅಪ್ಪಂದಿರ ಬಳಗ", "Marathi hearts, English eyes", "After the children sleep",
)  # fmt: skip
# Each as a row of the shelf: name, way, the languages its readers read in, the milestone it is in, its starter's sentence.
MADE_UP = [
    {"name": SUNDAY, "kind": "together", "languages": ["en"], "night": 1, "about": "We hear it every Sunday evening, and then we talk."},
    {"name": BUS, "kind": "apart", "languages": ["en", "kn"], "night": 2, "about": "For whoever reads on the way home, tired. We talk on Saturdays."},
    {"name": SCHOOL, "kind": "together", "languages": ["en"], "night": 1, "about": None},
    {"name": FATHERS, "kind": "letters", "languages": ["kn"], "night": 1, "about": "ಮಕ್ಕಳಿಗೆ ಓದಿ ಹೇಳುವ ಅಪ್ಪಂದಿರಿಗೆ."},
    {"name": PUNE, "kind": "apart", "languages": ["en"], "night": 1, "about": "We grew up with this book in Marathi, and read it again in English."},
    {"name": NIGHT, "kind": "letters", "languages": ["en"], "night": 2, "about": "For mothers who get an hour to themselves late at night."},
]  # fmt: skip

# (the request, the clubs that suit, the one that has to come first or None): six that one club suits, the three examples among them; two that two suit; two that nothing here suits.
REQUESTS = {
    "en": [
        ("Somebody to write to, without a fixed hour", {SLOW, MOTHERS, OWN, NIGHT}, SLOW),
        ("I read in Kannada", {KANNADA, FATHERS, OWN, BUS}, KANNADA),
        ("We do not read in the same language", {OWN, BUS}, OWN),
        ("I want to hear it together with others on a Sunday", {SUNDAY}, None),
        ("I only read on the bus after work", {BUS}, None),
        ("My grandmother read this to me in Marathi, is there anybody like that?", {PUNE}, None),
        ("Something for mothers", {MOTHERS, NIGHT}, None),
        ("I would like to talk about it aloud, not write", {SUNDAY, BUS, SCHOOL, PUNE}, None),
        ("A club that reads detective stories", set(), None),
        ("People who want to learn the guitar with me", set(), None),
    ],
    "kn": [
        ("ಪತ್ರ ಬರೆಯಲು ಜೊತೆ ಬೇಕು, ನಿಗದಿತ ಸಮಯ ಬೇಡ", {SLOW, MOTHERS, OWN, NIGHT, KANNADA, FATHERS}, SLOW),
        ("ನಾನು ಕನ್ನಡದಲ್ಲಿ ಓದುತ್ತೇನೆ", {KANNADA, FATHERS, OWN, BUS}, KANNADA),
        ("ನಾವು ಓದುವುದು ಒಂದೇ ಭಾಷೆಯಲ್ಲಿ ಅಲ್ಲ", {OWN, BUS}, OWN),
        ("ಭಾನುವಾರ ಎಲ್ಲರ ಜೊತೆ ಕೂತು ಕೇಳಬೇಕು", {SUNDAY}, None),
        ("ನಾನು ಕೆಲಸದಿಂದ ಮನೆಗೆ ಹೋಗುವಾಗ ಬಸ್ಸಿನಲ್ಲಿ ಮಾತ್ರ ಓದುತ್ತೇನೆ", {BUS}, None),
        ("ನಾನು ನನ್ನ ಮಗಳಿಗೆ ಓದಿ ಹೇಳುವ ಅಪ್ಪ", {FATHERS}, None),
        ("ಅಮ್ಮಂದಿರಿಗಾಗಿ ಏನಾದರೂ ಇದೆಯಾ", {MOTHERS, NIGHT}, None),
        ("ಬರೆಯುವುದು ಬೇಡ, ಮಾತಾಡಬೇಕು", {SUNDAY, BUS, SCHOOL, PUNE}, None),
        ("ಪತ್ತೇದಾರಿ ಕಥೆ ಓದುವ ಬಳಗ", set(), None),
        ("ನನ್ನ ಜೊತೆ ಗಿಟಾರ್ ಕಲಿಯುವವರು", set(), None),
    ],
    # Written on 29 December, before any was tried; one of them in Latin letters, as people type.
    # What came, once: each of the ten brought its club, or none where none suits. Of 13 sentences code threw out six, most because a club "writes", which only people do.
    "hi": [
        ("कोई चाहिए जिसे चिट्ठी लिखें, बिना तय समय के", {SLOW, MOTHERS, OWN, NIGHT, KANNADA, FATHERS}, SLOW),
        ("मुझे कन्नड़ में पढ़ना है", {KANNADA, FATHERS, OWN, BUS}, KANNADA),
        ("हम सब एक ही भाषा में नहीं पढ़ते", {OWN, BUS}, OWN),
        ("मुझे हिन्दी में पढ़ना है", {OWN}, None),
        ("इतवार को सबके साथ बैठकर सुनना है", {SUNDAY}, None),
        ("काम से लौटते हुए बस में ही पढ़ने का समय मिलता है", {BUS}, None),
        ("kuch maaon ke liye hai kya?", {MOTHERS, NIGHT}, None),
        ("लिखना नहीं, बोलकर बात करनी है", {SUNDAY, BUS, SCHOOL, PUNE}, None),
        ("जासूसी कहानियाँ पढ़ने वाला क्लब", set(), None),
        ("मेरे साथ गिटार सीखने वाले", set(), None),
    ],
}
