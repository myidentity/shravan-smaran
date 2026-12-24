from book.names import Name, lines_of, names_in, spelled_wrong

LINES = {1: "श्यामने विचारले.", 2: "आराम झाला.", 3: "रामने विचारले.", 4: "भाऊराव आले.", 5: "भाऊंनी ऐकले.", 6: "दोन भाऊ होते."}
SHYAM = Name({"mr": "श्याम", "en": "Shyam", "kn": "ಶ್ಯಾಮ", "ta": "ஷ்யாம்", "te": "శ్యామ్"}, stands_as=("श्याम",))
RAM = Name({"mr": "राम", "en": "Ram", "kn": "ರಾಮ"}, stands_as=("राम",))
BHAU = Name({"mr": "भाऊ", "en": "Bhau", "kn": "ಭಾವು"}, stands_as=("भाऊ",), not_in=(6,))
BHAURAO = Name({"mr": "भाऊराव", "en": "Bhaurao", "kn": "ಭಾವುರಾವ್"}, stands_as=("भाऊराव",))
KONKAN = Name({"mr": "कोकण", "ta": "கொங்கணம்", "en": "Konkan"}, stands_as=("कोकण",))
NAMES = [SHYAM, RAM, BHAU, BHAURAO, KONKAN]


def test_a_name_is_found_at_the_start_of_a_word_whatever_its_ending():
    assert lines_of(SHYAM, LINES, NAMES) == [1]
    assert lines_of(RAM, LINES, NAMES) == [3]


def test_the_longer_name_wins_and_an_ordinary_word_can_be_excepted():
    assert lines_of(BHAURAO, LINES, NAMES) == [4]
    assert lines_of(BHAU, LINES, NAMES) == [5]


def test_the_names_of_some_lines():
    assert names_in([1, 2, 5], LINES, NAMES) == [SHYAM, BHAU]


def test_a_name_missing_or_spelled_otherwise_is_seen():
    assert spelled_wrong(1, "Shyam asked.", "en", LINES, NAMES) is None
    assert spelled_wrong(1, "Sham asked.", "en", LINES, NAMES) == SHYAM
    assert spelled_wrong(1, "He asked.", "en", LINES, NAMES) == SHYAM
    assert spelled_wrong(1, "ಶ್ಯಾಮನು ಕೇಳಿದನು.", "kn", LINES, NAMES) is None
    assert spelled_wrong(1, "ಶಾಮನು ಕೇಳಿದನು.", "kn", LINES, NAMES) == SHYAM


def test_a_name_may_take_the_languages_own_endings():
    assert spelled_wrong(1, "ஷ்யாமின் கேள்வி.", "ta", LINES, NAMES) is None
    assert spelled_wrong(1, "శ్యాము అడిగాడు.", "te", LINES, NAMES) is None
    assert spelled_wrong(9, "கொங்கணத்தில்", "ta", {9: "कोकणात"}, NAMES) is None


def test_a_compound_name_may_be_written_with_a_space_or_a_hyphen():
    vat = Name({"mr": "वटसावित्री", "bn": "বটসাবিত্রী", "en": "Vat Savitri"}, stands_as=("वटसावित्री",))
    line = {7: "वटसावित्री आली."}
    assert all(spelled_wrong(7, text, "bn", line, [vat]) is None for text in ("বট সাবিত্রী এল।", "বট-সাবিত্রী এল।", "বটসাবিত্রী এল।"))
    assert spelled_wrong(7, "Vat-Savitri came.", "en", line, [vat]) is None
    assert spelled_wrong(7, "সাবিত্রী এল।", "bn", line, [vat]) == vat
