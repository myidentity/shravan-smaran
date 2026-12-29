import json
from dataclasses import replace

import pytest

from book import find_names
from book.books import BOOKS, FIRST
from book.languages import LANGUAGES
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


HEAD = "name\tkind\tstands as\tnot in\n"
OLD = [  # as Night One's names stand in the file, down to a spelling that nobody would give today
    {"kind": "person", "spelled": {"mr": "श्याम", "en": "Shyaam", "kn": "ಶ್ಯಾಮ್"}, "stands_as": ["श्याम"]},
    {"kind": "person", "spelled": {"mr": "भाऊ", "en": "Bhau", "kn": "ಭೌ"}, "stands_as": ["भाऊ"], "not_in": [31]},
]


@pytest.fixture
def the_book(tmp_path, monkeypatch):
    """A book of two nights whose names file holds two names already; its list holds a third, which stands in Night Two only."""
    nights = {1: {1: "श्यामने भाऊंना विचारले."}, 2: {2: "बयो आली."}}
    listed, names = tmp_path / "names.mr.tsv", tmp_path / "names.json"
    listed.write_text(f"{HEAD}श्याम\tperson\t\t\nभाऊ\tperson\t\t31\nबयो\tperson\t\t\n", encoding="utf-8")
    names.write_text(json.dumps(OLD, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    monkeypatch.setitem(BOOKS, FIRST.key, replace(FIRST, folder=tmp_path, into=("en", "kn")))
    monkeypatch.setattr(find_names, "lines_in", lambda language, night, book: nights[night])
    monkeypatch.setattr(find_names, "lines_of_the_book", lambda language, book: nights[1] | nights[2])
    return names


class SpellsBayo(StandIn):
    """The languages are asked at once, in no order: each gets the name in its own letters."""

    def _answer(self, **request):
        self.calls.append(request)
        (code,) = (code for code in SPELLED if f"Write each in {LANGUAGES[code].name}," in request["messages"][0]["content"])
        return written("1\t" + SPELLED[code].splitlines()[1].split("\t")[1])


def spelling_run(tmp_path, *more):
    client = SpellsBayo([])
    return find_names.main(["--spell", *more], env={}, make_client=lambda env: client, data=tmp_path), client


def test_only_a_name_that_the_file_does_not_have_is_asked_for_and_the_old_rows_stay_byte_for_byte(tmp_path, the_book):
    before = the_book.read_text(encoding="utf-8")
    code, client = spelling_run(tmp_path, "--yes")
    after = the_book.read_text(encoding="utf-8")
    assert code == 0 and len(client.calls) == 2
    assert not any(old in message["content"] for call in client.calls for message in call["messages"][1:] for old in ("श्याम", "भाऊ"))
    assert after.startswith(before.removesuffix("\n]\n")) and [row["spelled"]["mr"] for row in json.loads(after)] == ["श्याम", "भाऊ", "बयो"]


def test_a_name_may_stand_in_any_night_whichever_is_named(tmp_path, the_book, capsys):
    for night in ("1", "2"):
        code, _ = spelling_run(tmp_path, "--night", night)
        assert code == 0 and "spelling 1 names: about 2 requests" in capsys.readouterr().err


def test_where_every_name_is_spelled_nothing_is_asked_for(tmp_path, the_book, capsys):
    (tmp_path / "names.mr.tsv").write_text(f"{HEAD}श्याम\tperson\t\t\nभाऊ\tperson\t\t31\n", encoding="utf-8")
    before = the_book.read_bytes()
    code, client = spelling_run(tmp_path, "--yes")
    assert code == 0 and client.calls == [] and the_book.read_bytes() == before
    assert "Nothing was sent" in capsys.readouterr().err


def test_a_language_that_is_new_is_asked_for_alone_and_every_spelling_that_is_there_stays(tmp_path, the_book, monkeypatch, capsys):
    """Nobody would spell Shyaam so today, and it was looked over: it is not asked for again."""
    (tmp_path / "names.mr.tsv").write_text(f"{HEAD}श्याम\tperson\t\t\nभाऊ\tperson\t\t31\n", encoding="utf-8")
    monkeypatch.setitem(BOOKS, FIRST.key, replace(BOOKS[FIRST.key], into=("en", "kn", "hi")))
    client = StandIn([written("1\tश्याम\n2\tभाऊ")])
    assert find_names.main(["--spell", "--yes"], env={}, make_client=lambda env: client, data=tmp_path) == 0
    assert len(client.calls) == 1 and "Write each in Hindi," in client.calls[0]["messages"][0]["content"] and "about 1 requests" in capsys.readouterr().err
    rows = json.loads(the_book.read_text(encoding="utf-8"))
    assert [row["spelled"].pop("hi") for row in rows] == ["श्याम", "भाऊ"] and rows == OLD


def test_a_name_that_the_file_has_must_stay_in_the_list(tmp_path, the_book, capsys):
    """Dropped from the list by mistake it would be dropped from the file."""
    (tmp_path / "names.mr.tsv").write_text(f"{HEAD}श्याम\tperson\t\t\nबयो\tperson\t\t\n", encoding="utf-8")
    before = the_book.read_bytes()
    code, client = spelling_run(tmp_path, "--yes")
    assert code == 1 and client.calls == [] and the_book.read_bytes() == before and "भाऊ" in capsys.readouterr().err


def test_the_letter_of_dnyanoba_is_written_as_it_is_said():
    """ज्ञ is said dny in Marathi, and gy, jn or ny elsewhere: each is the name, another consonant is not."""
    fault = find_names.spelling_fault
    assert [fault("ज्ञानोबा", spelling, "en") for spelling in ("Dnyanoba", "Jnanoba", "Gyanoba")] == [None] * 3
    assert fault("ज्ञानोबा", "Kanoba", "en") and fault("ज्ञानोबा", "Dnyanota", "en")
    assert fault("ज्ञानोबा", "ஞானோபா", "ta") is None and fault("ज्ञानोबा", "ಜ್ಞಾನೋಬಾ", "kn") is None and fault("ज्ञानोबा", "ಕಾನೋಬಾ", "kn")


def test_tamil_writes_one_letter_for_c_and_for_s():
    """சந்திரசேன is how Tamil writes Chandrasen; it was refused four times, because its second ச stands for an S."""
    fault = find_names.spelling_fault
    assert fault("चंद्रसेन", "சந்திரசேன", "ta") is None and fault("चंद्रसेन", "சந்திரதேன", "ta")


def test_every_spelling_in_the_book_passes():
    wrong = [
        (name.spelled["mr"], language, fault)
        for name in load_names()
        for language in find_names.SCRIPTS
        if (fault := find_names.spelling_fault(name.spelled["mr"], name.spelled[language], language))
    ]
    assert wrong == []
