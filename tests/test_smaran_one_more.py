"""Cards that stand are put into one language more, and nothing else of them changes: `python -m worker.smaran.night --into hi`."""

import json
import shutil

import pytest

from book.books import BOOKS
from book.cards import cards_file, load_cards, sound_file
from tests.made_night import LINES
from tests.smaran_stand_ins import CardModels
from tests.stand_in import refused
from tests.test_smaran_night import KEY, YES, Run
from worker.smaran import night as command

INTO = ("--into", "hi")
HINDI = {
    "Where did Shyam hide the key?": "श्याम ने चाबी कहाँ छिपाई?", "A hidden key": "छिपी हुई चाबी।", "Shyam hid the key under the mat.": "श्याम ने चाबी चटाई के नीचे छिपाई।",
    "Shyam’s mother saw that the mat had moved.": "श्याम की माँ ने देखा कि चटाई सरक गई है।", "What did the rain do that night?": "उस रात बारिश ने क्या किया?", "The full well": "भरा हुआ कुआँ",
    "The rain filled the well to the brim.": "बारिश से कुआँ लबालब भर गया।", "What was the key for?": "चाबी किस काम की थी?", "Water behind a lock": "ताले के पीछे पानी", "The key opens the well.": "चाबी से कुआँ खुलता है।",
}  # fmt: skip


@pytest.fixture
def run(tmp_path, made_night, capsys):
    """The made-up cards as they stood before anybody had put them into Hindi."""
    run = Run(tmp_path, made_night, capsys)
    run.cards()
    run.file.write_text(without_hindi(run.file), encoding="utf-8")
    return run


def models(puts=None, backs=None):
    into = HINDI | (puts or {})
    return CardModels(puts=into, backs={text: ours for ours, theirs in HINDI.items() for text in (theirs, theirs.rstrip("।"))} | (backs or {}))


def without_hindi(path):
    whole = json.loads(path.read_text(encoding="utf-8"))
    for card in whole["cards"]:
        for text in (card["question"], card["title"], *card["points"]):
            text.pop("hi", None)
    return json.dumps(whole, ensure_ascii=False, indent=1) + "\n"


def test_only_the_cards_that_are_given_get_it_and_nothing_else_in_the_file_changes(run):
    before = run.file.read_text(encoding="utf-8")
    code, said = run(*INTO, *YES, models=models())
    assert code == 0, said
    assert without_hindi(run.file) == before, "not a letter of another language, no number, no order, no dropped card"
    cards = load_cards(run.file)
    assert [(card.number, card.stands_in("hi")) for card in cards] == [(1, True), (2, False), (3, True), (4, True), (5, False)]
    assert (cards[0].question["hi"], cards[0].title["hi"], [point["hi"] for point in cards[0].points]) == (
        "श्याम ने चाबी कहाँ छिपाई?", "छिपी हुई चाबी", ["श्याम ने चाबी चटाई के नीचे छिपाई।", "श्याम की माँ ने देखा कि चटाई सरक गई है।"],
    ), "a title has no stop"  # fmt: skip
    assert "Cards 1, 3 and 4 into Hindi" in said and "3 of 3 stand in Hindi" in said and LINES["hi"][5] in said, "each is shown with the book's line in it"
    assert [card.number for card in run.night().cards()] == [1, 3, 4]


def test_it_goes_the_road_of_the_other_languages_and_is_asked_for_in_this_one_alone(run):
    run(*INTO, *YES, models=models())
    asked = [request["messages"][0]["content"] for request in run.models.asked_to_put]
    assert len(asked) == 10 and all("from English into Hindi" in text and "Kannada" not in text for text in asked) and run.models.asked_to_write == []
    assert "It has at most 90 letters, with the spaces." in asked[0] and "It has at most 32 letters" in "".join(asked) and "{" not in "".join(asked)
    assert any("Shyam = श्याम" in text for text in asked)
    assert "ಶ್ಯಾಮ" not in run.models.everything_asked and len(run.models.asked_to_read_back) == 10
    first = next(card for card in run.record["cards"] if card["number"] == 1)
    assert first["language"] == "hi" and first["question_0"]["hi"] == "श्याम ने चाबी कहाँ छिपाई?" and len(first["read_back"]) == 4 and first["notes"] == []


def test_what_does_not_come_right_in_two_tries_is_left_out_and_told_and_the_rest_is_kept(run):
    wrong = models(puts={"The full well": ["ತುಂಬಿದ ಬಾವಿ", "The full well"]})
    code, said = run(*INTO, *YES, models=wrong)
    assert code == 0 and "Card 3: its title did not come right: “The full well”; last there was “The full well”" in said and "2 of 3 stand in Hindi" in said
    third = load_cards(run.file)[2]
    assert "hi" not in third.title and third.question["hi"] == "उस रात बारिश ने क्या किया?" and not third.stands_in("hi")
    code, said = run(*INTO, *YES, models=models())
    assert code == 0 and "Card 3 into Hindi" in said and [request["messages"][-1]["content"] for request in run.models.asked_to_put] == ["The full well"], "only what is lacking is asked for"
    assert load_cards(run.file)[2].stands_in("hi")


def test_what_has_no_room_is_asked_for_once_more_and_no_look_at_it_is_paid(run):
    long = "बारिश के पानी से ऊपर तक भरा हुआ एक बड़ा कुआँ"
    run(*INTO, *YES, models=models(puts={"The full well": [long, "भरा कुआँ"]}, backs={"भरा कुआँ": "The full well"}))
    assert load_cards(run.file)[2].title["hi"] == "भरा कुआँ" and long not in " ".join(run.models.questions)


def test_points_that_have_no_room_together_are_told_and_the_card_waits(run):
    whole = json.loads(run.file.read_text(encoding="utf-8"))
    whole["cards"][0]["points"].append({"en": "The mat had moved.", "kn": "ಚಾಪೆ ಸರಿದಿತ್ತು."})
    run.file.write_text(json.dumps(whole, ensure_ascii=False), encoding="utf-8")
    long = [text + " " + "बहुत " * 8 + "।" for text in ("श्याम ने चाबी चटाई के नीचे छिपाई", "श्याम की माँ ने देखा कि चटाई सरकी", "चटाई सरक गई थी")]
    assert max(map(len, long)) <= 90 and sum(map(len, long[:2])) <= 180 < sum(map(len, long))
    points = ("Shyam hid the key under the mat.", "Shyam’s mother saw that the mat had moved.", "The mat had moved.")
    code, said = run(*INTO, *YES, models=models(puts=dict(zip(points, long)), backs=dict(zip(long, points))))
    first = load_cards(run.file)[0]
    assert "Card 1: its points have" in said and "there is room for 180" in said and long[2] in said and not first.stands_in("hi")
    assert [point.get("hi") for point in first.points] == [*long[:2], None]


def test_without_yes_it_says_so_and_sends_nothing(run):
    before = run.file.read_bytes()
    code, said = run(*INTO, env={})
    assert code == 0 and "at most Rs 1.00" in said and "Nothing was sent." in said and run.models.requests == 0 and run.file.read_bytes() == before


def test_a_sentence_of_the_book_that_has_no_room_is_told_before_anything_is_sent(run):
    path = run.texts / "night-01.hi.tsv"
    path.write_text(path.read_text(encoding="utf-8").replace(LINES["hi"][9], "लंबी पंक्ति " * 8 + "।"), encoding="utf-8")
    code, said = run(*INTO, *YES, models=models())
    assert code == 1 and said.splitlines()[-1].startswith("In Hindi line 9, under card 3, has 97 letters: there is room for 90") and run.models.requests == 0


def test_where_the_part_has_no_text_in_it_nothing_is_sent(run):
    (run.texts / "night-01.hi.tsv").unlink()
    code, said = run(*INTO, *YES, models=models())
    assert code == 1 and "The book has no line 5 in Hindi yet." in said and run.models.requests == 0


def test_a_refusal_loses_nothing_and_leaves_the_file_as_it_was(run):
    before = run.file.read_bytes()
    code, said = run(*INTO, *YES, models=models(puts={"The full well": refused(402)}))
    assert code == 1 and run.file.read_bytes() == before and run.left_behind() == [run.file.name]


def test_its_sounds_are_made_alone_and_only_when_every_card_stands_in_it(run):
    code, said = run("--sounds", *INTO, *YES)
    assert code == 1 and "Card 1 does not stand in Hindi yet" in said and run.models.requests == 0
    run(*INTO, *YES, models=models())
    code, said = run("--sounds", *INTO, *YES)
    assert code == 0 and "6 sounds, of cards 1, 3 and 4" in said
    assert {request["language_code"] for request in run.models.asked_to_say} == {"hi-IN"}
    assert sorted(path.name for path in (run.sounds / "hi").glob("card-*")) == sorted(f"card-{n}-{side}.m4a" for n in (1, 3, 4) for side in ("front", "back"))
    assert not list((run.sounds / "kn").glob("card-*")) and sound_file(run.sounds, "hi", 1, "back").exists()
    said_aloud = [request["text"] for request in run.models.asked_to_say]
    assert f"ताले के पीछे पानी. चाबी से कुआँ खुलता है। {LINES['hi'][12]}" in said_aloud


@pytest.mark.parametrize("other", ["--again", "--more"])
def test_it_never_goes_with_what_makes_cards(run, other):
    before = run.file.read_bytes()
    with pytest.raises(SystemExit):
        command.main([*INTO, other, *YES], env=KEY, make_client=None, night=run.night(), data=run.data)
    assert run.file.read_bytes() == before


@pytest.mark.parametrize("book", BOOKS.values(), ids=lambda book: book.key)
def test_the_real_files_are_written_as_this_writes_them(book, tmp_path):
    """So that a language more is seen in a diff as that, and as nothing else."""
    for number, night in book.nights.items():
        real, copy = cards_file(night.read, book.folder, number), tmp_path / f"{number}.json"
        shutil.copy(real, copy)
        command.write_cards(copy, load_cards(copy))
        assert copy.read_bytes() == real.read_bytes()
