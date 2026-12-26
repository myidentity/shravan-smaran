"""The command that makes a night's cards, and then their sounds: what it says, what it sends, what it leaves behind."""

import json
import shutil
from dataclasses import replace
from datetime import datetime

import pytest

from book.cards import Card, cards_file, load_cards, sound_file, write_cards
from book.ledger import Ledger
from book.reading import Night
from tests.made_cards import CARDS
from tests.made_night import LINES, LINES_OF_TWO, TWO, TWO_FIRST, TWO_PART
from tests.smaran_stand_ins import CardModels, cards, english
from tests.stand_in import refused
from tests.worker_stand_ins import spend_everything
from worker.smaran import night as command

KEY = {"SARVAM_API_KEY": "a key"}
YES = ("--limit", "20", "--yes")
TODAY = datetime(2026, 12, 25, 18, 0)


class Run:
    """The command beside a night of its own, without cards; `cards` puts the five made-up ones there."""

    def __init__(self, folder, made_night, capsys):
        self.data, self.capsys = folder / "data", capsys
        self.texts, self.sounds, self.part = folder / "texts", folder / "sounds", made_night.part
        without = shutil.ignore_patterns("*cards.json", "card-*")
        shutil.copytree(made_night.folder, self.texts, ignore=without)
        shutil.copytree(made_night.sounds, self.sounds, ignore=without)
        shutil.copytree(made_night.sounds.with_name(TWO), self.sounds.with_name(TWO), ignore=without)
        self.file = cards_file(self.part, self.texts)
        self.models = CardModels()

    def __call__(self, *words, env=None, models=None):
        """Gives (the exit code, what it said)."""
        self.models = models or CardModels()
        code = command.main(
            [*words], env=KEY if env is None else env, make_client=self._client, night=self.night(), data=self.data, now=lambda: TODAY
        )
        said = self.capsys.readouterr()
        assert said.out == "" and "Traceback" not in said.err
        return code, said.err

    def _client(self, env):
        command.client_from(env)  # as the command does it: refuses without a key
        return self.models

    def night(self):
        return Night(folder=self.texts, sounds=self.sounds, part=self.part)

    def cards(self):
        write_cards(self.file, [Card(**card) for card in CARDS])

    @property
    def spent(self):
        return Ledger(self.data / "ledger.jsonl").spent()

    @property
    def record(self):
        return json.loads((self.data / "cards-2026-12-25.json").read_text(encoding="utf-8"))

    def left_behind(self):
        return sorted(path.name for path in self.texts.iterdir() if "card" in path.name)


@pytest.fixture
def run(tmp_path, made_night, capsys):
    return Run(tmp_path, made_night, capsys)


# The cards


def test_without_yes_it_says_what_it_costs_at_most_and_sends_nothing(run):
    for words in ((), ("--limit", "20")):
        code, said = run(*words, env={})
        assert code == 0 and "at most Rs 4.00" in said and "Nothing was sent. Add --limit RUPEES and --yes to send it." in said
    assert run.models.requests == 0 and run.left_behind() == [] and not run.data.exists()


def test_what_it_makes_is_what_the_app_gives_and_a_dropped_card_is_not_given(run):
    code, said = run(*YES)
    assert code == 0 and run.left_behind() == [run.file.name]
    made = load_cards(run.file)
    assert [card.number for card in run.night().cards()] == [1, 2, 3] and len(made) == 6
    whole = json.loads(run.file.read_text(encoding="utf-8"))
    whole["cards"][1]["dropped"] = True
    run.file.write_text(json.dumps(whole, ensure_ascii=False), encoding="utf-8")
    assert [card.number for card in run.night().cards()] == [1, 3, 4]
    assert [(card.question, card.title, card.points) for card in load_cards(run.file)] == [(card.question, card.title, card.points) for card in made]


def test_run_again_it_sends_nothing_and_says_so(run):
    run(*YES)
    before, rows = run.file.read_bytes(), (run.data / "ledger.jsonl").read_bytes()
    for words in (YES, (), ("--yes",)):
        code, said = run(*words, env={})
        assert code == 0 and "made already" in said and "Nothing was sent." in said
        assert run.models.requests == 0
    assert run.file.read_bytes() == before and (run.data / "ledger.jsonl").read_bytes() == rows


def test_again_makes_them_anew_and_the_sounds_of_the_old_ones_go(run):
    run.cards()
    run("--sounds", *YES)
    assert sound_file(run.sounds, "kn", 1, "back").exists()
    code, said = run("--again")
    assert "at most Rs 4.00" in said and run.models.requests == 0 and sound_file(run.sounds, "kn", 1, "back").exists()
    code, said = run("--again", *YES)
    assert code == 0 and [card.question["en"] for card in load_cards(run.file)][0] == "What did Shyam do at one?"
    assert not list(run.sounds.rglob("card-*")) and list(run.sounds.rglob("part-*")), "the book's own sound stays"


@pytest.mark.parametrize(
    "words, env, sentence",
    [
        (YES, {}, "No Sarvam key was found: put yours into the environment as SARVAM_API_KEY and run this again."),
        (("--yes",), KEY, "Say with --limit how many rupees may be spent in all, for example --limit 20."),
        (("--yes", "--limit", "much"), KEY, "Say with --limit how many rupees may be spent in all, for example --limit 20."),
        (("--yes", "--limit", "0"), KEY, "Say with --limit how many rupees may be spent in all, for example --limit 20."),
    ],
)
@pytest.mark.parametrize("sounds", [False, True])
def test_without_a_key_or_a_limit_it_says_so_in_one_sentence(run, words, env, sentence, sounds):
    if sounds:
        run.cards()
    code, said = run(*(["--sounds"] if sounds else []), *words, env=env)
    assert (code, said.splitlines()[-1]) == (1, sentence) and run.models.requests == 0
    assert not list(run.sounds.rglob("card-*")) and run.left_behind() == ([run.file.name] if sounds else [])


@pytest.mark.parametrize("sounds", [False, True])
def test_at_the_limit_nothing_is_sent(run, sounds):
    if sounds:
        run.cards()
    run.data.mkdir()
    spend_everything(run.data)  # five rupees
    code, said = run(*(["--sounds"] if sounds else []), "--limit", "5", "--yes")
    assert code == 1 and said.splitlines()[-1].startswith("Stopped at the limit of Rs 5.00: Rs 5.00 is spent")
    assert run.models.requests == 0


WHAT = "What did Shyam do at three?"


@pytest.mark.parametrize(
    "models",
    [
        lambda: CardModels([refused(401)]),
        lambda: CardModels(checks=[refused(403)]),
        lambda: CardModels(puts={WHAT: refused(401)}),
        lambda: CardModels(backs={"ಶ್ಯಾಮ ಇ": refused(401)}),
    ],
    ids=["written", "proved", "put into Kannada", "read back"],
)
def test_wherever_sarvam_refuses_it_ends_in_one_sentence_and_the_cards_that_were_there_stay(run, models):
    code, said = run(*YES, models=models())
    assert code == 1 and said.splitlines()[-1] in ("Sarvam refused (status 401).", "Sarvam refused (status 403).")
    assert run.left_behind() == []
    run.cards()
    before = run.file.read_bytes()
    assert run("--again", *YES, models=models())[0] == 1 and run.file.read_bytes() == before


def test_a_silence_of_the_model_that_writes_ends_in_one_sentence_too(run):
    code, said = run(*YES, models=CardModels([TimeoutError(), TimeoutError()]))
    assert (code, said.splitlines()[-1]) == (1, "Sarvam did not answer in time.") and run.left_behind() == []


def test_a_file_that_breaks_off_while_it_is_written_is_not_there(run, monkeypatch):
    def half(path, cards):
        path.write_text('{"cards": [', encoding="utf-8")
        raise OSError("no room")

    monkeypatch.setattr(command, "write_cards", half)
    code, said = run(*YES)
    assert code == 1 and "could not be written" in said.splitlines()[-1] and run.left_behind() == []


def test_it_stops_by_itself_at_what_it_says_it_costs_at_most(run, monkeypatch):
    assert command.MOST_FOR_THE_CARDS == 4
    run.data.mkdir()
    spend_everything(run.data)
    monkeypatch.setattr(command, "MOST_FOR_THE_CARDS", 0.15)
    code, said = run("--limit", "100", "--yes")
    assert code == 1 and "Stopped at the limit of Rs 5.15" in said and 5 < run.spent <= 5.15 and run.left_behind() == []


def test_when_none_stands_there_is_no_file_and_it_says_so(run):
    code, said = run(*YES, models=CardModels(doubts={"Do the lines tell this": 0.1}))
    assert code == 1 and said.splitlines()[-1] == "No card stood, so none were written." and run.left_behind() == []
    assert len(run.record["cards"]) == 4 * 6


def test_when_fewer_than_three_stand_it_keeps_them_and_says_how_many(run):
    doubts = {f'says: "Shyam at {word}"': 0.1 for word in ("one", "two", "three", "four")}
    code, said = run(*YES, models=CardModels(doubts=doubts))
    assert code == 0 and "Only 2 of 3 there" in said and len(run.night().cards()) == 2


def drop(run, *numbers):
    write_cards(run.file, [replace(card, dropped=card.number in numbers) for card in load_cards(run.file)])


def test_more_keeps_what_was_read_with_its_numbers_and_sounds_and_puts_the_new_ones_into_the_books_order(run):
    words = ("one", "two", "three", "four", "five", "six")
    run(*YES, models=CardModels(doubts={f'says: "Shyam at {word}"': 0.1 for word in words[3:]}))
    drop(run, 1, 3)
    before = {card.number: card for card in load_cards(run.file)}
    sound = sound_file(run.sounds, "en", 2, "front")
    sound.write_bytes(b"a sound")
    code, said = run("--more", *YES, models=CardModels([cards(*(english(n) for n in range(6)))]))
    now = load_cards(run.file)
    assert code == 0 and [(card.number, card.line) for card in now] == [(1, 5), (2, 6), (3, 7), (4, 8), (5, 9), (6, 10)]
    assert all(card == before[card.number] for card in now if card.number in before) and sound.read_bytes() == b"a sound"
    assert [card.number for card in run.night().cards()] == [2, 4, 5]
    assert "Card 4, line 8" in said and "Card 2, line 6" not in said, "only the new ones are to be read"


def test_when_three_are_left_no_more_are_asked_for(run):
    run(*YES)
    drop(run, 1, 2, 3)
    code, said = run("--more", *YES)
    assert code == 0 and "3 cards are given already" in said and "Nothing was sent." in said and run.models.requests == 0


def test_when_nothing_more_stands_the_file_stays_as_it_is(run):
    run(*YES)
    drop(run, 1, 2, 3, 4, 5)
    before = run.file.read_bytes()
    code, said = run("--more", *YES, models=CardModels(doubts={"Do the lines tell this": 0.1}))
    assert code == 1 and said.splitlines()[-1] == "No card stood, so none were written." and run.file.read_bytes() == before


# What whoever reads the cards is shown


def test_every_card_is_shown_with_the_books_line_and_what_came_back_of_its_kannada(run):
    _, said = run(*YES)
    for text in ("What did Shyam do at two?", "ಶ್ಯಾಮ ಏನು ಮಾಡಿದ ಆ?", "Shyam at two", "ಶ್ಯಾಮ ಆ", LINES["en"][6], LINES["kn"][6], LINES["mr"][6]):
        assert text in said, text
    assert "Card 2, line 6" in said and said.count("What did Shyam do at two?") == 2, "once as it was made, and once as it came back"
    assert "The machine found nothing" in said and "read by no reader" in said and "`dropped`" in said and "`drawing`" in said
    assert "checked" not in said.lower()


def test_what_the_reading_back_finds_is_marked_there_and_in_what_is_kept_and_the_card_is_not_touched(run):
    other = {"ಶ್ಯಾಮ ಆ": "Shyam wins a prize"}
    _, said = run(*YES, models=CardModels(backs=other, doubts={"Shyam wins a prize": 0.2}))
    [line] = [line for line in said.splitlines() if "Shyam wins a prize" in line]
    assert "0.20" in line and "SOMETHING ELSE" in line
    assert "It says something else on card 2: drop it." in said
    [found] = [row for card in run.record["cards"] for row in card["read_back"] if row["found"]]
    assert (found["back"], found["same"], found["text"]) == ("Shyam wins a prize", 0.2, "ಶ್ಯಾಮ ಆ")
    assert not any(card.dropped for card in load_cards(run.file)), "whoever reads them drops it"


def test_everything_that_was_asked_every_score_and_why_a_card_fell_is_kept(run):
    models = CardModels(doubts={'says: "Shyam at one"': 0.123, 'says: "Shyam hid key 2 at two."': 0.2})
    _, said = run(*YES, models=models)
    kept = run.record
    assert len(kept["asked"]) == run.models.requests
    first, second = kept["cards"][:2]
    assert (first["number"], first["notes"]) == (None, ["the lines do not tell its title (0.12)"])
    assert (second["number"], second["notes"]) == (1, ["left out, the lines do not tell it (0.20): Shyam hid key 2 at two."])
    assert 0.123 in [score for one in kept["asked"] for score in (one.get("scores") or {}).values()]
    assert "Line 5, “Shyam at one”: the lines do not tell its title (0.12)" in said
    assert "cards-2026-12-25.json" in said
    run("--again", *YES)
    assert (run.data / "cards-2026-12-25-2.json").exists() and run.record == kept, "what a day has kept is not written over"


# The sounds


def test_the_sounds_say_what_they_cost_and_are_made_for_the_cards_that_are_given(run):
    run.cards()
    code, said = run("--sounds", env={})
    assert code == 0 and "12 sounds" in said and "cards 1, 3 and 4" in said and "Nothing was sent." in said and run.models.requests == 0
    code, said = run("--sounds", *YES)
    assert code == 0 and len(run.models.asked_to_say) == 12 and run.night().card_sound("kn", 4, "back")
    assert run.spent == pytest.approx(sum(len(one["text"]) for one in run.models.asked_to_say) * 2 / 1000)
    before = run.spent
    code, said = run("--sounds", *YES, env={})
    assert code == 0 and "Nothing was sent." in said and run.models.requests == 0 and run.spent == before


def test_when_the_whole_cannot_be_paid_no_sound_is_begun(run):
    run.cards()
    code, said = run("--sounds", "--limit", "0.5", "--yes")
    assert code == 1 and "Stopped at the limit" in said and run.models.requests == 0


def test_a_sound_that_does_not_come_is_named_and_made_alone_the_next_time(run):
    run.cards()
    code, said = run("--sounds", *YES, models=CardModels(voices=[refused(500)]))
    assert code == 1 and "card 1, front, English" in said and "Run the same command again" in said.splitlines()[-1]
    code, said = run("--sounds", *YES)
    assert code == 0 and len(run.models.asked_to_say) == 1


def test_without_a_card_there_is_nothing_to_say(run):
    code, said = run("--sounds", *YES)
    assert code == 1 and said.splitlines()[-1].startswith("No card is given") and run.models.requests == 0


def test_cards_are_not_made_anew_together_with_their_sounds(run, capsys):
    with pytest.raises(SystemExit):
        run("--again", "--sounds")
    capsys.readouterr()


# Night Two


def cards_of_two(*lines):
    """Six cards on lines of Night Two, as the model gives them: 14 and those after it, or on these."""
    return cards(*(english(line - TWO_FIRST, line=line, words=LINES_OF_TWO["mr"][line]) for line in lines or range(TWO_FIRST, TWO_FIRST + 6)))


def test_a_nights_cards_are_made_from_its_own_lines_before_the_night_is_here_and_their_numbers_go_on(run):
    """`my_cards` holds nothing but a number: with a second card 1 somebody would be shown the wrong one."""
    run.cards()
    assert len(run.night().nights) == 1, "without its cards the night is not here"
    code, said = run("--night", "2", *YES, models=CardModels([cards_of_two()]))
    made = load_cards(cards_file(TWO_PART, run.texts, night=2))
    assert code == 0 and [(card.number, card.line) for card in made] == [(6 + n, 14 + n) for n in range(6)], "Night One's file goes to number 5"
    [asked] = run.models.asked_to_write
    assert LINES_OF_TWO["mr"][TWO_FIRST] in repr(asked) and "Bhika is a boatman." in repr(asked) and LINES["mr"][13] not in repr(asked)
    assert "Shyam found a brass key." not in repr(run.models.asked_to_check), "and they are held against no line of another night"
    assert load_cards(run.file) == [Card(**card) for card in CARDS], "Night One's stay as they are"


def test_no_card_of_a_night_is_made_before_the_night_before_it_has_its_own(run):
    code, said = run("--night", "2", *YES)
    assert code == 1 and "Night 1 has no cards yet" in said and run.models.requests == 0


def test_more_cards_of_night_two_go_on_after_its_own(run):
    run.cards()
    run("--night", "2", *YES, models=CardModels([cards_of_two()]))
    file = cards_file(TWO_PART, run.texts, night=2)
    write_cards(file, [replace(card, dropped=card.number > 7) for card in load_cards(file)])
    run("--night", "2", "--more", *YES, models=CardModels([cards_of_two(16, 17, 18, 19, 20, 21)]))
    given = [(card.number, card.line) for card in load_cards(file) if not card.dropped]
    assert given == [(6, 14), (7, 15), (12, 20), (13, 21)], "the four that were dropped are not taken again, and keep their numbers"


def test_again_takes_only_the_sounds_of_its_own_night(run):
    run.cards()
    run("--sounds", *YES)
    run("--night", "2", *YES, models=CardModels([cards_of_two()]))
    code, said = run("--night", "2", "--sounds", *YES)
    ones, twos = (lambda: sorted(run.sounds.rglob("card-*"))), (lambda: sorted(run.sounds.with_name(TWO).rglob("card-*")))
    before = ones()
    assert code == 0 and len(before) == 12 and [path.name for path in twos()][:2] == ["card-6-back.m4a", "card-6-front.m4a"] and len(twos()) == 12
    code, said = run("--night", "2", "--again", *YES, models=CardModels([cards_of_two()]))
    assert code == 0 and twos() == [] and ones() == before
    run("--night", "2", "--sounds", *YES)
    code, said = run("--again", *YES)
    assert code == 0 and ones() == [] and len(twos()) == 12


def test_a_night_that_does_not_exist_is_no_choice(run, capsys):
    with pytest.raises(SystemExit):
        run("--night", "3")
    assert "--night" in capsys.readouterr().err
