import pytest

from book import find_names
from book.ledger import Ledger
from book.names import Name, load_names, save_names
from book.sarvam import Plain
from tests.stand_in import StandIn, never_called, written

LINES = {1: "श्यामने बयोला विचारले.", 2: "तो नागपुराकडे गेला.", 3: "खोताने कुणब्याला मारले."}
SPELLED = {  # one answer a language: the two names in it
    "en": "1\tShyam\n2\tBayo",
    "kn": "1\tಶ್ಯಾಮ\n2\tಬಯೊ",
    "hi": "1\tश्याम\n2\tबयो",
    "ta": "1\tஷ்யாம்\n2\tபயோ",
    "te": "1\tశ్యామ్\n2\tబయో",
    "bn": "1\tশ্যাম\n2\tবয়ো",
    "gu": "1\tશ્યામ\n2\tબયો",
}
TWO = [Name({"mr": "श्याम"}, ("श्याम",), (), "person"), Name({"mr": "बयो"}, ("बयो",), (), "person")]


def finder(tmp_path, answers, limit=5):
    client = StandIn(answers)
    ledger = Ledger(tmp_path / "ledger.jsonl", limit)
    return find_names.Finder(client, ledger, LINES, sleep=lambda s: None, at_once=1, work=tmp_path / "names"), client


def test_a_name_that_does_not_stand_in_the_text_is_dropped(tmp_path):
    maker, client = finder(tmp_path, [written("श्याम\tperson\nरावण\tperson\nनागपूर\tplace")])
    assert maker.find() == {"श्याम": "person", "नागपूर": "place"}  # an ending may have changed its last letters


def test_an_answer_that_was_cut_off_is_asked_again_and_then_said(tmp_path):
    maker, client = finder(tmp_path, [written("श्याम\tper", finish="length"), written("श्याम\tperson")])
    assert maker.find() == {"श्याम": "person"}
    maker, client = finder(tmp_path, [written("श्याम\tper", finish="length")] * 4)
    with pytest.raises(Plain, match="cut off"):
        maker.find()


def test_each_name_is_spelled_in_every_script(tmp_path):
    maker, client = finder(tmp_path, [written(SPELLED[code]) for code in find_names.SCRIPTS])
    shyam, bayo = maker.spell(TWO)
    assert shyam.spelled["en"] == "Shyam" and shyam.spelled["kn"] == "ಶ್ಯಾಮ" and shyam.spelled["mr"] == "श्याम"
    assert bayo.spelled["gu"] == "બયો" and bayo.stands_as == ("बयो",)
    assert len(client.calls) == 7


def test_a_spelling_in_the_wrong_script_is_asked_again_alone(tmp_path):
    answers = [written(SPELLED[code]) for code in find_names.SCRIPTS]
    answers[1:2] = [written("1\tश्याम\n2\tಬಯೊ"), written("1\tಶ್ಯಾಮ")]
    maker, client = finder(tmp_path, answers)
    assert maker.spell(TWO)[0].spelled["kn"] == "ಶ್ಯಾಮ"
    assert "बयो" not in client.calls[2]["messages"][1]["content"]


def test_a_spelling_that_is_there_is_not_paid_for_again(tmp_path):
    answers = [written(SPELLED[code]) for code in find_names.SCRIPTS]
    first, client = finder(tmp_path, answers)
    names = first.spell(TWO)
    again, client = finder(tmp_path, [])
    assert again.spell(TWO) == names and client.calls == []


def test_a_spelling_with_another_consonant_is_refused():
    """The Kannada for खोत with a hard T is another word: "fake"."""
    fault = find_names.spelling_fault
    assert "consonants" in fault("खोत", "ಖೋಟ್", "kn")
    assert fault("श्रीकृष्ण", "ஸ்ரீகிருஷ்ணா", "ta") is None
    assert fault("खोत", "ಖೋತ್", "kn") is None
    assert fault("खोत", "கோத்", "ta") is None
    assert fault("भाऊ", "ಭಾವು", "kn") is None
    assert fault("पुंडलीक", "ಪುಂಡಲಿಕ", "kn") is None
    assert fault("सावित्री", "সাবিত্রী", "bn") is None
    assert fault("मांग", "মাং", "bn") is None and fault("मांग", "মাঙ্গ", "bn") is None
    assert fault("वऱ्हाड", "বড়হাড", "bn") is None and fault("वडवली", "বড়বলী", "bn") is None  # a flap, for ड or र
    assert fault("त्रिभुवनमंदिर", "த்ரிபுவன்தீந்தார்", "ta") is not None


def test_an_english_spelling_with_a_letter_too_many_is_refused():
    fault = find_names.spelling_fault
    assert fault("मालगुजार", "Malgujarn", "en") and fault("कोकण", "Kokann", "en") and fault("खोत", "Kho", "en")
    assert fault("खोत", "Khota", "en") and fault("मांग", "Manga", "en") and fault("मालगुजार", "Malgujaar", "en")
    assert fault("धर्म", "Dharma", "en") is None and fault("बयो", "Bayo", "en") is None
    right = {"मालगुजार": "Malgujar", "कोकण": "Konkan", "खोत": "Khot", "हरिश्चंद्र": "Harishchandra", "जगदंबा": "Jagdamba"}
    right |= {"श्रीकृष्ण": "Shrikrishna", "ज्येष्ठ": "Jyeshtha", "भाऊराव": "Bhaurao", "वऱ्हाड": "Varhad", "मांग": "Mang"}
    assert [name for name, spelling in right.items() if fault(name, spelling, "en")] == []


def test_a_kept_spelling_that_no_longer_passes_is_asked_again(tmp_path):
    first, client = finder(tmp_path, [written(SPELLED[code]) for code in find_names.SCRIPTS])
    first.spell(TWO)
    path = tmp_path / "names" / "en.json"
    path.write_text(path.read_text().replace("Bayo", "Bayon"))
    again, client = finder(tmp_path, [written("2\tBayo")])
    assert again.spell(TWO)[1].spelled["en"] == "Bayo" and len(client.calls) == 1


def test_the_looked_over_list_is_read_and_each_name_must_stand_in_the_text(tmp_path):
    path = tmp_path / "list.tsv"
    path.write_text("name\tkind\tstands as\tnot in\nश्याम\tperson\t\t\nनागपूर\tplace\tनागपुर\t\nबयो\tperson\t\t2,3\n")
    shyam, nagpur, bayo = find_names.listed(path, LINES)
    assert shyam.stands_as == ("श्याम",) and nagpur.stands_as == ("नागपुर",) and bayo.not_in == (2, 3)
    path.write_text("name\tkind\tstands as\tnot in\nरावण\tperson\t\t\n")
    with pytest.raises(Plain, match="रावण"):
        find_names.listed(path, LINES)


def test_the_names_file_is_read_back_as_it_was_written(tmp_path):
    names = [Name({"mr": "भाऊ", "en": "Bhau"}, ("भाऊ",), (31,), "person"), Name({"mr": "बयो", "en": "Bayo"}, ("बयो",))]
    save_names(names, tmp_path / "names.json")
    assert load_names(tmp_path / "names.json") == names


def test_without_yes_nothing_is_sent(tmp_path, capsys):
    code = find_names.main(["--find"], env={}, make_client=never_called, data=tmp_path)
    shown = capsys.readouterr()
    assert code == 0 and "Nothing was sent" in shown.err and "Rs " in shown.err
