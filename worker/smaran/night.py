"""Makes the cards of a night's part, the same for everybody; and then, when they have been read against the lines, their sounds.

    python -m worker.smaran.night                                  (sends nothing: says what it costs at most)
    python -m worker.smaran.night --limit RUPEES --yes             (makes the cards: sends, and costs)
    python -m worker.smaran.night --more --limit RUPEES --yes      (keeps the cards that were not dropped, and makes more until three are given)
    python -m worker.smaran.night --titles RECORD ...              (keeps them too, and goes on with those cards of an earlier making that fell by nothing but their title)
    python -m worker.smaran.night --sounds --limit RUPEES --yes    (makes the sounds of those that are given)
    python -m worker.smaran.night --into hi --limit RUPEES --yes   (adds one language more to those that are given, and changes nothing else of them; with --sounds its sounds alone)

With `--night 2` each does the same for Night Two, whose cards have the numbers after those of Night One: what somebody has kept is known by the number alone. With `--book` it does it
for another book, whose cards begin where its lines do, and touches no file of the first.
The cards are ONE file beside the book's texts, and part of the book. Where it is there, nothing is sent; `--again` makes them anew, and the
sounds of the old ones go. Whoever reads them sets `dropped` and `drawing` in the file, and changes no word; with
`--more` a card keeps its number and its sounds. What was asked for, every score
and why a card fell is kept in `data/`.
"""

import argparse
import asyncio
import os
import sys
from datetime import datetime
from pathlib import Path

from sarvamai import AsyncSarvamAI

from book.cards import DRAWINGS, GIVEN, cards_file, load_cards, write_cards
from book.languages import LANGUAGES
from book.ledger import DATA, Ledger
from book.night import add_book_arguments, chosen
from book.prices import rupees, speech_cost
from book.reading import Night
from book.sarvam import KEY_NAME, Plain, client_from_environment, run_plainly, tell
from worker.asking import Purse, limit_of
from worker.smaran.given import ENGLISH
from worker.smaran.making import ASKED_AT_MOST, Making
from worker.smaran.one_more import OneMore, lacking, must_have_its_lines, seen
from worker.smaran.record import Record
from worker.smaran.shown import found_by_the_machine, listed, shown, what_went
from worker.smaran.titles import fallen_by_their_title
from worker.smaran.voices import say_them, to_be_said

MOST_FOR_THE_CARDS = 4.0  # rupees: the making stops by itself before it passes them, whatever `--limit` says
MOST_FOR_ONE_MORE = 1.0  # and before this, where three cards are put into one language more
NOTHING_WAS_SENT = "Nothing was sent. Add --limit RUPEES and --yes to send it."


def client_from(env):
    client_from_environment(env)  # refuses in a plain sentence when there is no key
    return AsyncSarvamAI(api_subscription_key=env[KEY_NAME].strip())


class Command:
    """One run. `book`: a `book.reading.Night`, `args.night` one of its nights. `data` is the folder of the ledger and of what is kept."""

    def __init__(self, args, env, make_client, book, data, now):
        self._args, self._env, self._make_client = args, env, make_client
        self._book, self._night, self._data, self._now = book, book.in_the_making(args.night), data, now
        self._titles = getattr(args, "titles", None)  # the record of an earlier making, whose cards go on
        self._ledger = data / "ledger.jsonl"
        self._file = _file_of(self._night)

    def run(self):
        if self._args.sounds:
            self._sounds()
        else:
            self._into(self._args.into) if self._args.into else self._cards()

    def _cards(self):
        kept = load_cards(self._file) if self._adds else []
        if why := self._none_wanted(kept):
            tell(f"{why} Nothing was sent.")
            return
        after = self._highest_before()
        fallen = fallen_by_their_title(Path(self._titles), self._night) if self._titles else None
        asked = f"Six cards are asked for, and again while fewer than {GIVEN} stand, {ASKED_AT_MOST} times at most. "
        if fallen is not None:
            asked = f"{len(fallen)} cards that fell by their title are asked for another one. "
        tell(f"{asked}Each is proved, put into the other languages and read back: at most Rs {MOST_FOR_THE_CARDS:.2f} ({self._spent()}).")
        if not self._args.yes:
            tell(NOTHING_WAS_SENT)
            return
        limit, client = limit_of(self._args.limit), self._make_client(self._env)
        limit = min(limit, Ledger(self._ledger).spent() + MOST_FOR_THE_CARDS)
        cards, came_back = self._made(client, Purse(self._ledger, limit=limit), kept, after, fallen)
        self._keep(sorted([*kept, *cards], key=lambda card: card.line))
        self._tell_of(cards, came_back, len(cards) + _given_of(kept))

    @property
    def _adds(self):
        """Whether the cards that are there stay."""
        return bool(self._args.more or self._titles)

    def _none_wanted(self, kept):
        """Why no card is asked for, or None."""
        if self._adds:
            return f"{GIVEN} cards are given already." if _given_of(kept) >= GIVEN else None
        if self._file.exists() and not self._args.again:
            return f"The cards of this part are made already: {self._file}. --more makes more where some were dropped, --again makes them anew."
        return None

    def _highest_before(self):
        """The highest number that a card of the night before has, also a dropped one."""
        if self._args.night == 1:
            return self._book.book.line - 1
        before = load_cards(_file_of(self._book.in_the_making(self._args.night - 1)))
        if not before:
            raise Plain(f"Night {self._args.night - 1} has no cards yet, and the numbers of these go on after it: make those first.")
        return max(card.number for card in before)

    def _made(self, client, purse, kept, after, fallen=None):
        """`fallen`: rows of a record, which go on with another title; without them new cards are written."""
        record = Record()
        making = Making(self._night, record.client(client), purse, record, kept, after)

        async def make():
            cards = await (making.cards() if fallen is None else making.with_new_titles(fallen))
            return cards, await making.read_back(cards)

        try:
            cards, came_back = asyncio.run(make())
        except TimeoutError:
            raise Plain("Sarvam did not answer in time.") from None
        finally:
            if record.cards:
                for one in what_went(record.cards):
                    tell(one)
                tell(f"What was asked for, every score and what fell is kept in {record.write(self._data, self._now())}.")
        if not cards:
            raise Plain("No card stood, so none were written.")
        return cards, came_back

    def _keep(self, cards, sounds_go=True):
        """The file is there whole or not at all. When they are made anew the sounds of the cards before go first: under the same numbers they
        would say other words."""
        half = self._file.with_name(f"half-{self._file.name}")
        try:
            write_cards(half, cards)
            for old in [] if self._adds or not sounds_go else self._night.sounds.glob("*/card-*-*.m4a"):
                old.unlink()
            half.replace(self._file)
        except OSError as problem:
            raise Plain(f"{self._file} could not be written ({type(problem).__name__}).") from None
        finally:
            half.unlink(missing_ok=True)

    def _into(self, language):
        """Adds this language to the cards that are given. The file is written once, whole, and only their texts in this language are new in it."""
        cards, name = load_cards(self._file), LANGUAGES[language].name
        todo = lacking(cards, language)
        if not todo:
            tell(f"{'No card is given here' if not _given_of(cards) else f'Every card that is given stands in {name}'}. Nothing was sent.")
            return
        must_have_its_lines(self._night, language, todo)
        numbers = listed([card.number for card in todo])
        tell(f"Card{'s' if len(todo) > 1 else ''} {numbers} into {name}, text by text, and read back: at most Rs {MOST_FOR_ONE_MORE:.2f} ({self._spent()}).")
        if not self._args.yes:
            tell(NOTHING_WAS_SENT)
            return
        limit, client, record = limit_of(self._args.limit), self._make_client(self._env), Record()
        purse = Purse(self._ledger, limit=min(limit, Ledger(self._ledger).spent() + MOST_FOR_ONE_MORE))
        more = OneMore(self._night, language, record.client(client), purse, record)

        async def make():
            whole, notes = await more.added(cards, todo)
            self._keep(whole, sounds_go=False)  # before they are read back: what is paid for is kept
            stand = [card for card in whole if card.number in notes and card.stands_in(language)]
            return stand, notes, await more.read_back(stand)

        try:
            stand, notes, came_back = asyncio.run(make())
        except TimeoutError:
            raise Plain("Sarvam did not answer in time.") from None
        finally:
            tell(f"What was asked for and every score is kept in {record.write(self._data, self._now())}.")
        tell("\n".join(["", *shown([seen(card, language) for card in stand], came_back, self._night)]))
        for number, why in notes.items():
            for one in why:
                tell(f"Card {number}: {one}")
        tell(
            f"{len(stand)} of {len(todo)} stand in {name}. Read each against the lines and the English. What did not come, or says something else, is put right by hand in {self._file}, in {name} "
            f"alone, and said so in the README of the book. Then make the sounds with --sounds --into {language}. Done: {self._spent()}."
        )

    def _tell_of(self, cards, came_back, stand):
        tell("\n".join(["", *shown(cards, came_back, self._night)]))
        if stand < GIVEN:
            tell(f"Only {stand} of {GIVEN} there{'' if self._titles else f': six cards were asked for {ASKED_AT_MOST} times, and the others fell'}.")
        tell(found_by_the_machine(cards, came_back))
        tell(
            f"Now read every one of these in English against the lines of the book. In {self._file} set `dropped` to true on what is not so, and give each its "
            f"`drawing` ({', '.join(DRAWINGS)}), no two of the first {GIVEN} the same. Change no word. Then make the sounds with --sounds."
        )
        tell(f"Done: {self._spent()}.")

    def _sounds(self):
        language = self._args.into
        if behind := language and lacking(load_cards(self._file), language):
            raise Plain(f"Card {behind[0].number} does not stand in {LANGUAGES[language].name} yet: put it into it first, with --into {language} alone.")
        if not self._night.cards():
            raise Plain("No card is given: make them first, without --sounds, and leave one that is not dropped.")
        todo = to_be_said(self._night, (language,) if language else None)
        if not todo:
            tell("Every side of the cards that are given has its sound. Nothing was sent.")
            return
        letters = sum(len(one.text) for one in todo)
        numbers = sorted({one.number for one in todo})
        tell(
            f"{len(todo)} sounds, of card{'s' if len(numbers) > 1 else ''} {listed(numbers)}: {letters} characters, {rupees(speech_cost(letters))} "
            f"({self._spent()}). Make them when the cards have been read against the lines."
        )
        if not self._args.yes:
            tell(NOTHING_WAS_SENT)
            return
        purse = Purse(self._ledger, limit=limit_of(self._args.limit))
        client = self._make_client(self._env)
        purse.check(speech_cost(letters))  # all of them, or none is begun
        failed = asyncio.run(say_them(todo, client, purse))
        tell(f"Made {len(todo) - len(failed)} in {self._night.sounds}: {self._spent()}.")
        if failed:
            names = "; ".join(f"card {one.number}, {one.side}, {LANGUAGES[one.language].name}" for one in failed)
            raise Plain(f"These did not come: {names}. Run the same command again, it makes only what is missing.")

    def _spent(self):
        return f"the ledger holds Rs {Ledger(self._ledger).spent():.2f}"


def _file_of(night):
    return cards_file(night.part, night.folder, night.number)


def _the_book(night, key):
    """That book as everybody reads it: `night` itself, or one of those beside it, whether it is here already or not."""
    return next(book for book in (night, *night.beside) if book.book.key == key)


def _given_of(cards):
    return sum(not card.dropped for card in cards)


def _arguments(argv):
    parser = argparse.ArgumentParser(prog="python -m worker.smaran.night", description="Make the cards of a night's part, or their sounds.")
    add_book_arguments(parser)
    parser.add_argument("--limit", help="stop before the ledger's sum passes this many rupees")
    parser.add_argument("--yes", action="store_true", help="really send it (this costs); without it nothing is sent")
    which = parser.add_mutually_exclusive_group()
    which.add_argument("--again", action="store_true", help="make the cards anew although they are there; the sounds of the old ones go")
    which.add_argument("--more", action="store_true", help="keep the cards that were not dropped, and make more until three are given")
    which.add_argument("--titles", metavar="RECORD", help="keep them too, and go on with the cards of this file of an earlier making that fell by nothing but their title, with another one")
    which.add_argument("--sounds", action="store_true", help="make the sounds of the cards that are given, after they have been read against the lines")
    parser.add_argument("--into", metavar="CODE", choices=[code for code in LANGUAGES if code != ENGLISH], help="add this language to the cards that are given, and nothing else; with --sounds: its sounds alone")
    args = parser.parse_args(argv)
    if args.into and (args.again or args.more or args.titles):
        parser.error("--into changes no card: it goes alone, or with --sounds")
    return args


def main(argv=None, env=None, make_client=client_from, night=None, data=DATA, now=datetime.now):
    args = _arguments(argv)
    env = os.environ if env is None else env

    def run():
        book, _ = chosen(args)
        Command(args, env, make_client, _the_book(night or Night(), book.key), Path(data), now).run()

    return run_plainly(run)


if __name__ == "__main__":
    sys.exit(main())
