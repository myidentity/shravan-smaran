"""What somebody says aloud in a talk, on the pages of the others who read another language: who gets it, when, and that Svaram, the store and the money are as without it. By a
made-up clock and with nothing paid. The Kannada is read by no reader."""

import asyncio
import logging

import pytest

from book.ledger import Ledger
from tests.stand_in import refused
from tests.worker_discussion_sarvam import ACROSS, HARMLESS, HID, Sarvam
from tests.worker_discussion_scene import Scene
from tests.worker_evening_scene import evening, to_the_end  # noqa: F401 (a fixture)
from tests.worker_stand_ins import ANNA, BINA, CHITRA, play, purse_in
from worker.aloud import asked_to_put_across, names_met, words_given
from worker.asking import OutOfMoney
from worker.discussion import across
from worker.discussion.requests import Requests

BOTH = (("kn", "en"), ("en", "kn"))
HERS, HERS_EN = "ನನ್ನ ಅಜ್ಜಿಯೂ ಹೀಗೇ ಮರ ಸುತ್ತುತ್ತಿದ್ದರು.", "My grandmother used to walk round a tree like that too."
HIS, HIS_KN = "I liked the well behind the house.", "ಮನೆಯ ಹಿಂದಿನ ಬಾವಿ ನನಗೆ ಇಷ್ಟ ಆಯ್ತು."
ASKS, ASKS_KN = "Where is the key?", "ಕೀಲಿ ಎಲ್ಲಿದೆ?"
LINES = {HERS: HERS_EN, HIS: HIS_KN, ASKS: ASKS_KN}


@pytest.fixture
def run(tmp_path, made_night):
    """One talk after the other, each with a store and a ledger of its own: many are held against the same talk without the lines."""
    folders = iter(tmp_path / str(number) for number in range(9))

    def run(walk, **with_it):
        folder = next(folders)
        folder.mkdir()
        scene = Scene(folder, made_night, **with_it)

        async def whole():
            scene.start()
            await walk(scene)
            await asyncio.sleep(0.5)

        play(whole())
        return scene

    return run


def sarvam(**with_it):
    return Sarvam(**{"lines": dict(LINES), "of": {"I liked": HARMLESS}, "english": {HERS: "His grandmother walked round a tree."}} | HARMLESS | with_it)


def says(text=HERS, person=BINA, then=15.0, asks=False):
    async def walk(scene):
        scene.opens(person)
        if asks:
            scene.presses(person, "ask")
        await scene.says(person, text)
        await asyncio.sleep(then)

    return walk


def of_chitras_page(scene, language):
    scene.db.execute("UPDATE people SET language = ? WHERE id = ?", (language, CHITRA))


def told_but_lines(scene):
    """All that was told, but the lines for another's page: when, to whom and what."""
    return [{name: what for name, what in vars(one).items() if name not in ("stored", "discussion", "q")} | {"at": round(one.at, 3)} for one in scene.told if one.t != "put_across"]


# Who gets it.


def test_what_she_says_stands_on_his_page_in_his_language_with_her_own_words(run):
    async def walk(scene):
        of_chitras_page(scene, "kn")
        await says()(scene)

    scene = run(walk, sarvam=sarvam(), people=(ANNA, BINA, CHITRA), across=BOTH)
    (line,) = scene.of("put_across")
    assert line.to == [ANNA], "not on her own, and not on that of another who reads Kannada"
    assert {name: what for name, what in vars(line).items() if name not in ("at", "to", "stored")} == {
        "t": "put_across", "discussion": scene.number, "person": BINA, "language": "kn", "text": HERS_EN, "said": HERS,
    }  # fmt: skip


def test_what_he_asks_svaram_aloud_stands_on_hers_and_the_answer_comes_as_ever(run):
    with_lines, without = (run(says(ASKS, ANNA, asks=True), sarvam=sarvam(), across=pairs) for pairs in (BOTH, ()))
    (line,) = with_lines.of("put_across")
    assert (line.to, line.person, line.language, line.text, line.said) == ([BINA], ANNA, "en", ASKS_KN, ASKS)
    assert with_lines.of("says")[0].kind == "answer" and told_but_lines(with_lines) == told_but_lines(without)


def test_she_gets_nothing_of_her_own_also_after_she_has_changed_the_language_of_her_page(run):
    """Her ear goes on hearing the language in which it was opened."""
    async def walk(scene):
        scene.opens(BINA)
        scene.db.execute("UPDATE people SET language = 'en' WHERE id = ?", (BINA,))
        await scene.says(BINA, HERS)
        await asyncio.sleep(15)

    assert [(line.to, line.language) for line in run(walk, sarvam=sarvam(), across=BOTH).of("put_across")] == [([ANNA], "kn")]


def test_it_is_asked_for_once_for_each_language_and_not_for_each_reader(run):
    scene = run(says(), sarvam=sarvam(), people=(ANNA, BINA, CHITRA), across=BOTH)
    assert [line.to for line in scene.of("put_across")] == [[ANNA, CHITRA]] and len(scene.sarvam.asked("line")) == 1


def test_it_is_asked_in_the_words_that_were_measured_with_what_this_talk_knows(run, made_night):
    scene = run(says(), sarvam=sarvam(), across=BOTH)
    names, words = names_met(made_night, 9), words_given(made_night, "kn", "en")
    assert len(names) < len(names_met(made_night, made_night.nights[-1].last)), "whom the talk has not come to is named to no model"
    assert [one["messages"] for one in scene.sarvam.asked("line")] == [asked_to_put_across(HERS, "kn", "en", names, ("Anna", "Bina", ""), words)] and names and words


@pytest.mark.parametrize("text", ["ಹೌದು", "ಹೌದು."])
def test_one_word_too_although_it_is_not_checked(run, text):
    assert [line.said for line in run(says(text), sarvam=sarvam(), across=BOTH).of("put_across")] == [text]


def test_also_in_a_language_in_which_svaram_puts_nobody_right(run):
    scene = run(says(), sarvam=sarvam(), silent_in=("kn",), across=BOTH)
    assert scene.of("put_across") and scene.sarvam.asked_to_check == []


def test_where_everybody_reads_the_same_language_nothing_is_asked_and_nothing_sent(run):
    scene = run(says(HIS, ANNA), sarvam=sarvam(), people=(ANNA, CHITRA), across=BOTH)
    assert not scene.of("put_across") and scene.sarvam.asked("line") == [] and scene.said == [(ANNA, "remark", HIS)]


def test_a_typed_question_goes_to_no_other_page(run):
    async def walk(scene):
        scene.types(ANNA, ASKS)
        await asyncio.sleep(15)

    scene = run(walk, sarvam=sarvam(), across=BOTH)
    assert not scene.of("put_across") and scene.sarvam.asked("line") == [] and scene.of("says")


def test_in_an_open_evening_there_is_none(evening):  # noqa: F811
    """Neither of what she says nor of a turn of the three, also if somebody stood there who reads another language."""
    async def walk(scene):
        dev = max(one.id for one in scene.store.people(scene.club) if one.played)
        scene.db.execute("UPDATE people SET language = 'kn' WHERE id = ?", (dev,))
        scene.lead.came(dev)
        await to_the_end(scene)
        scene.opens(scene.visitor)
        await scene.says(scene.visitor, HIS)
        await asyncio.sleep(15)
        assert (scene.visitor, "remark", HIS) in scene.said

    scene = evening(walk, across=BOTH)
    assert not scene.of("put_across") and scene.sarvam.asked("line") == []


def test_who_comes_later_is_told_nothing_of_it_and_who_has_gone_neither(run):
    async def walk(scene):
        scene.opens(BINA)
        await scene.says(BINA, HERS)
        await asyncio.sleep(1.6)  # the remark has ended, and the line is on its way
        scene.lead.went(ANNA)
        scene.lead.came(CHITRA)
        await asyncio.sleep(10)
        assert scene.sarvam.asked("line") and not scene.of("put_across")
        await scene.says(BINA, HERS)
        await asyncio.sleep(10)
        assert [line.to for line in scene.of("put_across")] == [[CHITRA]], "she is there for what is said next"
        scene.lead.came(ANNA)
        await asyncio.sleep(1)
        assert len(scene.of("put_across")) == 1

    run(walk, sarvam=sarvam(goes_wrong={"line": 1.0}), across=BOTH)


def test_who_reads_another_language_by_the_time_it_is_there_is_not_sent_the_old_one(run):
    async def walk(scene):
        scene.opens(BINA)
        await scene.says(BINA, HERS)
        await asyncio.sleep(1.6)
        of_chitras_page(scene, "kn")
        await asyncio.sleep(10)

    assert [line.to for line in run(walk, sarvam=sarvam(goes_wrong={"line": 1.0}), people=(ANNA, BINA, CHITRA), across=BOTH).of("put_across")] == [[ANNA]]


# The option.


@pytest.mark.parametrize(("directions", "lines"), [((("kn", "en"),), [HERS_EN]), ((("en", "kn"),), [HIS_KN]), ((), []), (BOTH, [HERS_EN, HIS_KN])])
def test_only_in_the_directions_that_are_named(run, directions, lines):
    async def walk(scene):
        scene.opens(ANNA), scene.opens(BINA)
        await scene.says(BINA, HERS)
        await asyncio.sleep(5)
        await scene.says(ANNA, HIS)
        await asyncio.sleep(15)

    scene = run(walk, sarvam=sarvam(), across=directions)
    assert [line.text for line in scene.of("put_across")] == lines and len(scene.sarvam.asked("line")) == len(lines)
    assert [one.english for one in scene.of("heard")[-1].stored] == ["His grandmother walked round a tree."] and len(scene.said) == 2


# No line rather than a wrong one, and in time or not at all.


def test_what_does_not_come_right_twice_is_sent_to_nobody_and_all_else_is_as_ever(run):
    with_lines = run(says(), sarvam=sarvam(lines={HERS: [HERS, "ಅವಳು"]}), across=BOTH)
    assert len(with_lines.sarvam.asked("line")) == 2 and not with_lines.of("put_across")
    without = run(says(), sarvam=sarvam())
    assert told_but_lines(with_lines) == told_but_lines(without) and "heard" in with_lines.kinds
    assert with_lines.said == without.said


@pytest.mark.parametrize(("written_after", "takes", "comes"), [(4.0, 1.5, True), (4.6, 1.0, True), (4.6, 1.5, False)])
def test_the_six_seconds_count_from_her_last_word(run, written_after, takes, comes):
    """The ear writes her words down only so many seconds after the last of them, and the remark ends 0.2 seconds later."""
    async def walk(scene):
        scene.opens(BINA)
        hearer = scene.ears[BINA][0].hearer
        hearer.speech_began()
        await asyncio.sleep(1)
        hearer.speech_ended()
        await asyncio.sleep(written_after)
        hearer.words(HERS)
        await asyncio.sleep(12)

    scene = run(walk, sarvam=sarvam(goes_wrong={"line": takes}), across=BOTH)
    assert [line.at for line in scene.of("put_across")] == ([pytest.approx(1 + written_after + 0.2 + takes)] if comes else [])
    assert scene.sarvam.asked("line") and all(line.at <= 1 + 6 for line in scene.of("put_across"))


def test_where_she_speaks_on_they_count_from_the_moment_in_which_the_remark_was_taken(run):
    async def walk(scene):
        scene.opens(BINA)
        hearer = scene.ears[BINA][0].hearer
        hearer.speech_began()
        await asyncio.sleep(1)
        hearer.words(HERS)
        await asyncio.sleep(8)  # and she has not fallen quiet
        scene.closes(BINA)
        await asyncio.sleep(3)

    assert run(walk, sarvam=sarvam(), across=BOTH).of("put_across")


def test_the_lines_of_one_come_in_her_order_and_nobody_waits_for_anothers(run):
    first, second = "ಮೊದಲ ಮಾತು ಇದು.", "ಎರಡನೇ ಮಾತು."
    lines = {first: [(1.85, HERS), "The first."], second: "The second.", HIS: HIS_KN}

    async def walk(scene):
        scene.opens(BINA)
        await scene.says(BINA, first)  # taken for ended at 2.5, and right after its second try, at 4.5
        await asyncio.sleep(1.55)
        await scene.says(BINA, second, seconds=0.1)  # taken for ended at 4.15, and by itself it would be there before the first
        await asyncio.sleep(15)

    scene = run(walk, sarvam=sarvam(lines=lines), across=BOTH)
    assert [line.text for line in scene.of("put_across")] == ["The first.", "The second."]

    async def both_at_once(scene):
        scene.opens(ANNA), scene.opens(BINA)
        await asyncio.gather(scene.says(BINA, first), scene.says(ANNA, HIS))
        await asyncio.sleep(15)

    lines[first] = [(1.85, HERS), "The first."]
    scene = run(both_at_once, sarvam=sarvam(lines=lines), across=BOTH)
    assert [line.person for line in scene.of("put_across")] == [ANNA, BINA]


# Svaram first.


@pytest.mark.parametrize("wrong", [1.9, refused(429), refused(500), ValueError("quonkwick")], ids=["slow", "too many", "a fault", "whatever"])
def test_a_line_never_holds_svaram_up_and_never_makes_a_check_or_an_answer_fail(run, wrong):
    async def walk(scene):
        scene.opens(ANNA), scene.opens(BINA)
        await scene.says(ANNA, HID)
        await asyncio.sleep(15)
        await scene.says(BINA, HERS)
        await asyncio.sleep(0.2)
        scene.presses(ANNA, "ask")
        await scene.says(ANNA, ASKS)
        await asyncio.sleep(20)

    right = {"of": {"grandmother": HARMLESS}, "lines": dict(LINES) | {HID: "ಶ್ಯಾಮ ಕೀಲಿಯನ್ನು ಬಾವಿಯಲ್ಲಿ ಬಚ್ಚಿಟ್ಟ."}}
    with_lines = run(walk, sarvam=Sarvam(english={HERS: "His grandmother."}, goes_wrong={"line": wrong}, **right), across=BOTH)
    without = run(walk, sarvam=Sarvam(english={HERS: "His grandmother."}, **right))
    assert told_but_lines(with_lines) == told_but_lines(without) and [one.kind for one in with_lines.of("says")] == ["fact", "fact", "answer", "answer"]
    assert len(with_lines.sarvam.asked("line")) >= 3 and with_lines.sarvam.too_many == 0


@pytest.fixture
def requests(monkeypatch):
    """The `Requests` of the scene, once it has begun."""
    made = []
    begin = Requests.__init__
    monkeypatch.setattr(Requests, "__init__", lambda self, *given: made.append(self) or begin(self, *given))
    return made


@pytest.mark.parametrize(("busy_for", "comes"), [(2.0, True), (9.0, False)])
def test_while_the_requests_at_once_are_at_their_most_a_line_waits_or_is_dropped_and_the_answer_comes_as_ever(run, requests, busy_for, comes):
    """Five may be under way, and three of them begin together where a remark is checked: so a line begins only beside one other at the most."""
    async def walk(scene):
        scene.opens(ANNA)
        scene.presses(ANNA, "ask")
        await scene.says(ANNA, ASKS)
        await asyncio.sleep(1.4)
        for _ in range(3):  # they end 2 seconds after the line is wanted, or long after it is of any use
            requests[-1]._under_way.begin(scene.sarvam._takes_its_time("others"), 60.0)
        await asyncio.sleep(20)

    def made_up():
        return sarvam(goes_wrong={"others": busy_for + 0.1, "question": 0.5, "line": 1.0}, lines={ASKS: [ASKS, ASKS_KN]})

    scenes = [run(walk, sarvam=made_up(), across=pairs) for pairs in (BOTH, ())]
    assert [scene.sarvam.too_many for scene in scenes] == [0, 0]
    assert told_but_lines(scenes[0]) == told_but_lines(scenes[1]) and scenes[0].of("says")[0].kind == "answer"
    assert [line.text for line in scenes[0].of("put_across")] == ([ASKS_KN] if comes else [])
    assert len(scenes[0].sarvam.asked("line")) == 2 * comes, "to have waited has cost it neither of its two tries"


# The money.


def test_a_line_that_cannot_be_paid_is_dropped_by_itself_and_svaram_goes_on(run, monkeypatch):
    async def none_left(*given):
        raise OutOfMoney("Stopped.")

    monkeypatch.setattr(Requests, "line", none_left)

    async def walk(scene):
        await says()(scene)
        await says(ASKS, ANNA, asks=True)(scene)

    scene = run(walk, sarvam=sarvam(), across=BOTH)
    assert not scene.of("put_across") and not scene.of("cannot") and scene.of("says")[0].kind == "answer"


@pytest.mark.parametrize(("left", "comes"), [(1.99, False), (2.2, True)])
def test_the_lines_stop_while_the_talk_has_two_rupees_left_so_that_questions_outlive_them(run, tmp_path, caplog, left, comes):
    with Ledger(tmp_path / "ledger.jsonl", limit=100).hold("test", "something", 5.0) as entry:
        entry.settle("something", 5.0)

    caplog.set_level(logging.INFO)

    async def walk(scene):
        await says()(scene)
        await says(ASKS, ANNA, asks=True)(scene)

    scene = run(walk, sarvam=sarvam(), purse=purse_in(tmp_path, limit=5.0 + left), across=BOTH)
    assert bool(scene.of("put_across")) is comes is bool(scene.sarvam.asked("line"))
    assert ("less than Rs 2.0 is left" in caplog.text) is not comes, "whoever runs it finds out why there is none"
    assert scene.of("says")[0].kind == "answer" and not scene.of("cannot")


def test_once_svaram_cannot_help_any_more_there_is_no_line(run, tmp_path):
    async def walk(scene):
        await says(HIS, ANNA, asks=True)(scene)
        assert scene.of("cannot")
        scene.lead.has_said(scene.microphones[ANNA], HIS, False)  # even if a microphone were heard
        await asyncio.sleep(10)

    scene = run(walk, sarvam=sarvam(), purse=purse_in(tmp_path, limit=0.0), across=BOTH)
    assert not scene.of("put_across") and scene.sarvam.asked("line") == []


# What is kept of it.


def test_the_store_and_what_svaram_is_given_are_byte_for_byte_as_without_a_line(run):
    with_lines, without = (run(says(), sarvam=sarvam(), across=pairs) for pairs in (BOTH, ()))
    assert [name for name, _ in with_lines.sarvam.asked_to_write] == ["english", "line"], "and Svaram's own request goes first"
    assert with_lines.of("put_across") and with_lines.said == without.said == [(BINA, "remark", "His grandmother walked round a tree.")]
    assert with_lines.sarvam.asked("english") == without.sarvam.asked("english") and with_lines.sarvam.asked_to_check == without.sarvam.asked_to_check


def test_nothing_of_a_line_stands_in_the_store_or_the_ledger_or_a_log(run, caplog):
    caplog.set_level(logging.DEBUG)
    said = "ನನ್ನ zibbledorf ಕಥೆ."
    scene = run(says(said), sarvam=sarvam(lines={said: ["The ಕಥೆ.", "My zibbledorf story."]}), across=BOTH)
    assert [line.text for line in scene.of("put_across")] == ["My zibbledorf story."]
    kept = "".join("\n".join(scene.db.iterdump()).split()) + scene.purse.path.read_text() + caplog.text + repr([vars(one) for one in caplog.records])
    assert "zibbledorf" not in kept and "did not come right into en: another script" in caplog.text


def test_after_the_end_nothing_is_told_and_nothing_goes_on(run):
    async def walk(scene):
        scene.opens(BINA)
        await scene.says(BINA, HERS)
        await asyncio.sleep(1.6)
        assert scene.sarvam.asked("line")
        await scene.lead.close()
        left = [task for task in asyncio.all_tasks() if "Across" in repr(task)]
        await asyncio.sleep(10)
        assert left == [] and not scene.of("put_across")

    run(walk, sarvam=sarvam(goes_wrong={"line": 1.0}), across=BOTH)


def test_a_line_that_goes_wrong_in_an_unforeseen_way_ends_no_other(run, monkeypatch, caplog):
    looks, look = [], across.names_met

    def names_of(*given):
        looks.append(1)
        if len(looks) == 1:
            raise RuntimeError("quonkwick")
        return look(*given)

    monkeypatch.setattr(across, "names_met", names_of)

    async def walk(scene):
        await says()(scene)
        await scene.says(BINA, "ಹೌದು")
        await asyncio.sleep(10)

    scene = run(walk, sarvam=sarvam(), across=BOTH)
    assert [line.text for line in scene.of("put_across")] == [ACROSS["English"]] and "RuntimeError" in caplog.text and "quonkwick" not in caplog.text
