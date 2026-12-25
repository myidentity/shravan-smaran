"""Made-up cards about the made-up night, put into a store as the worker leaves them there."""

from server.db import new_number

ENGLISH = {"question": "Where did Shyam hide the key?", "title": "A hidden key", "points": "Shyam hid the key.\nThe mat lay over the key."}
KANNADA = {"question": "ಶ್ಯಾಮ ಕೀಲಿಯನ್ನು ಎಲ್ಲಿ ಬಚ್ಚಿಟ್ಟ?", "title": "ಬಚ್ಚಿಟ್ಟ ಕೀಲಿ", "points": "ಶ್ಯಾಮ ಕೀಲಿಯನ್ನು ಬಚ್ಚಿಟ್ಟ.\nಚಾಪೆ ಕೀಲಿಯ ಮೇಲಿತ್ತು."}


def set_in(db, person=None, discussion=None, line=13, state="made"):
    sql = "INSERT INTO card_sets (person, discussion, line, state, wanted_at) VALUES (?, ?, ?, ?, 0)"
    return db.execute(sql, (person, discussion, line, state)).lastrowid


def card_in(db, card_set, holders, line=5, texts=(("en", ENGLISH), ("kn", KANNADA))):
    """One card, and a copy for each of `holders`. Gives its id and {holder: the number of their copy}."""
    card = db.execute("INSERT INTO cards (card_set, line) VALUES (?, ?)", (card_set, line)).lastrowid
    for language, text in texts:
        row = (card, language, text["question"], text["title"], text["points"])
        db.execute("INSERT INTO card_texts (card, language, question, title, points) VALUES (?, ?, ?, ?, ?)", row)
    numbers = {holder: new_number() for holder in holders}
    for holder, number in numbers.items():
        db.execute("INSERT INTO held_cards (number, person, card) VALUES (?, ?, ?)", (number, holder, card))
    return card, numbers
