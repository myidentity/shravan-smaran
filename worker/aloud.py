"""What somebody says aloud in a talk, on its way onto the page of another who reads another language: what the model that writes is asked, what code sees wrong with what
came, and the two tries that a line has inside its few seconds.

It is of a letter's kind (`worker/letter.py`), not `discussion.texts.INTO_ENGLISH`, which reports to Svaram what was said and turns "I" into "he": the line stays the
speaker's own. A line that does not come right, or not in time, is no line: the others have heard her voice all the same.

Measured on lines that were said (`tests/aloud.py`): from English into Kannada every bar held in the run that counts. From Kannada into English the first bar fell in the run that
counts, and again in a third: about one line in seven says something else.
"""

import asyncio
import logging
import re
from typing import NamedTuple

from book.languages import LANGUAGES
from book.names import JOINERS, load_names
from worker.alarm import now
from worker.asking import NotTaken, OutOfMoney
from worker.checks import yes_or_no
from worker.discussion.names import IN_THE_STORY
from worker.letter import ENGLISH, words_in_it
from worker.letters import BYTES_A_LETTER, as_a_word, names_of_the_story, script_of, scripts_in
from worker.not_met import not_met
from worker.of_a_book import from_english
from worker.told import sentences

log = logging.getLogger(__name__)

IN_TIME = 6.0  # seconds from her last word: the talk has gone on
TRIES = 2  # requests to the model that writes, whatever was wrong with the first
SILENT = 2.0  # seconds after which a request counts as failed, so that there is time for the second
TOO_MANY = 0.6  # seconds to wait where Sarvam said that too many came at once
SAME = 0.5
NOT_IN_TALK = ("commit sin",)  # rows of the words file that no line is handed: its Kannada word is also what people cry over somebody they pity, and "poor thing" came back as "Oh, commit sin."
# And one that a line is not handed where the word is another one: it is an aunt, and it is "I cried", or "we", as the last word of a sentence. "I read this and cried." came back as "... and became an aunt."
ANOTHER_WORD = {"aunt": re.compile(r"(?:^|[\s.!?।,])ನಾ[ನವ][ುೂ](?=[\s,])[^.!?।]*(?<=[\s,])ಅತ್ತೆ(?:ವು)?\s*(?:[.!?।]|$)")}
TIMES_AS_LONG, LETTERS_MORE = 2, 40  # what comes may be so much longer than what was said
A_RUN = 6  # so many words of the task in a row, and the model has given its instruction back

FRIENDS = "First names of the friends in this talk: {friends}. Where one of them is named, write the name as it stands here, letter for letter, whatever the language.\n"


class Wording(NamedTuple):
    """What the model that writes is asked in one direction, as it was measured: a word of it changed, and it is another one."""

    task: str
    story: str  # how the names of the story are handed over
    things: str  # and the book's words
    examples: tuple = ()  # as people say it, each with the same in the other language
    every_row: bool = False  # of the words file: the verbs and the words of every day too, which a letter and a card are given


# The Kannada of the examples was written by the AI that builds this app and read by no reader.
INTO_KANNADA = Wording(
    task="""\
Friends in a book club talk with each other about a story that they have heard together. One of them said something aloud
in {source}, and a machine wrote it down. You put it into {target} for a friend who hears her voice and does not know
{source}: her own words, as she herself would say them to her friends in {target}, plain and as short as they were.

They stay hers: "I" stays "I", "my mother" stays "my mother", "we" stays "we", "you" stays "you". Never tell about the
speaker as "he" or "she". Where she does not say whose mother she means, do not say it either: "the mother".
Who does it to whom stays the same: who hears, sees, asks or calls, and who is heard, seen, asked or called.
All of it and no more: every person, thing, place and number that she names stands in it, nothing is added, nothing put right
even where it is wrong about the story, nothing softened or made more polite. A question stays a question: do not answer it.
Write whole and right sentences of spoken {target}, never word for word. A cry, or an answer of one or two words, becomes what
people cry or answer in {target} at such a moment, and stays as short. An {english} word in the middle of it is a word like
the others.
{names}Give her words in {target} and nothing else: no heading, no quotation marks around them, no note, no word of these
instructions.
""",
    story="People and places of the story are written so, letter for letter: {spelled}. The machine may have misheard one of these; then write it as it is written here. "
    "Guess at nothing else.\n",
    things="In the book these are the same: {spelled}. Write them so where she means just that.\n",
    examples=(
        ("Yeah, me too.", "ಹೌದು, ನನಗೂ ಹಾಗೇ."),
        ("My father used to sing that when we were small.", "ನಾವು ಚಿಕ್ಕವರಿದ್ದಾಗ ನನ್ನ ಅಪ್ಪ ಅದನ್ನ ಹಾಡ್ತಿದ್ರು."),
        ("Did you hear how the mother asked him?", "ತಾಯಿ ಅವನನ್ನ ಹೇಗೆ ಕೇಳಿದಳು ಅಂತ ನೀವು ಕೇಳಿದ್ರಾ?"),
        ("Oh my goodness!", "ಅಯ್ಯೋ ದೇವರೇ!"),
        ("Did he understand her?", "ಅವನಿಗೆ ಅವಳ ಮಾತು ಅರ್ಥ ಆಯ್ತಾ?"),
    ),
)
# From Kannada into English three wordings were measured, and together they changed 17 of 120 lines. This one, the first, changed the smallest share, 3 of 30, and is taken for that: of
# lines by which it was not chosen it may well change more. The one above changed 5 of 30, a third one 9 of 60.
FROM_KANNADA = Wording(
    task="""\
Friends in a book club talk with each other about a story that they have heard together. One of them said something aloud
in {source}, and a machine wrote it down. You put it into {target} for a friend who hears her voice and does not know
{source}: her own words, as she herself would say them to her friends in {target}, plain and as short as they were.

They stay hers: "I" stays "I", "my mother" stays "my mother", "we" stays "we", "you" stays "you". Never tell about the
speaker as "he" or "she". Where she does not say whose mother she means, do not say it either: "the mother".
All of it and no more: nothing added, nothing left out, every number as she said it, nothing put right even where it is
wrong about the story, nothing softened or made more polite. A question stays a question: do not answer it. One or two
words stay one or two words. An {english} word in the middle of it is a word like the others.
{names}Give her words in {target} and nothing else: no heading, no quotation marks around them, no note, no word of these
instructions.
""",
    story="People and places of the story are written so: {spelled}. The machine may have misheard one of these; then write it as it is written here. "
    "Guess at nothing else.\n",
    things="These words are the book's: {spelled}.\n",
    examples=(
        ("ಹೌದು, ನನಗೂ ಹಾಗೇ.", "Yeah, me too."),
        ("ನಾವು ಚಿಕ್ಕವರಿದ್ದಾಗ ನನ್ನ ಅಪ್ಪ ಅದನ್ನ ಹಾಡ್ತಿದ್ರು.", "My father used to sing that when we were small."),
        ("ತಾಯಿ ಅವನನ್ನ ಹೇಗೆ ಕೇಳಿದಳು ಅಂತ ನೀವು ಕೇಳಿದ್ರಾ?", "Did you hear how the mother asked him?"),
    ),
    every_row=True,
)
WORDINGS = {("en", "kn"): INTO_KANNADA, ("kn", "en"): FROM_KANNADA}
NOT_MEASURED = INTO_KANNADA._replace(examples=())  # any other direction: no line of one is to be shown before it is measured
SAYS_THE_SAME = (
    'Somebody said in {source}: "{said}" Another person reads this in {target}: "{line}" Does the {target} say the same as the {source}: the same '
    'people, each doing the same, "I" and "my" where she says it of herself, the same number, the same yes or no, with nothing more and nothing less?'
)
BETWEEN_FRIENDS = "Friends talk about a story they have heard. A name of the story may have been written down wrongly in the {source}; that is no difference.\n{names}"


# What the models are asked.


def names_met(night, line):
    """The people, gods and places of the story that a talk at this line has come to: those that `INTO_ENGLISH` is given, in every spelling."""
    later = not_met(night, line)
    return [name for name in load_names() if name.kind in IN_THE_STORY and name not in later]


def words_given(night, source, target):
    """The rows of the words file that go along, as each direction was measured. Into Kannada only the names of things, the banyan, the vow: of the others "ashamed" came
    back in its bare form in the middle of a sentence. From Kannada all of them went along, and stay, though they pull at a line there too; but for `NOT_IN_TALK`."""
    if ENGLISH not in (source, target):
        return []
    rows = from_english(sentences(night, target if source == ENGLISH else source), night.book)
    given = [*rows["words"], *(rows.get("on_cards", []) if _wording(source, target).every_row else [])]
    return [row for row in given if row[0] not in NOT_IN_TALK]


def asked_to_put_across(said, source, target, names, friends, words=()):
    """The messages for the model that writes. `names`: the story's, as `names_met` gives them; `friends`: the first names of the club's people as each was typed;
    `words`: what `words_given` gives."""
    if source == target:
        raise ValueError("what was said is put into another language than its own")
    into = LANGUAGES[target].name
    told, wording = _names_told(source, target, names, friends), _wording(source, target)
    if spelled := words_in_it(said, source, [row for row in words if not (row[0] in ANOTHER_WORD and ANOTHER_WORD[row[0]].search(said))]):
        told += wording.things.format(spelled=", ".join(spelled))
    task = wording.task.format(source=LANGUAGES[source].name, target=into, english=LANGUAGES[ENGLISH].name, names=told)
    messages = [{"role": "system", "content": task}]
    for one, same in wording.examples:
        messages += [{"role": "user", "content": one}, {"role": "assistant", "content": same}]
    return [*messages, {"role": "user", "content": said}]


def _wording(source, target):
    return WORDINGS.get((source, target), NOT_MEASURED)


def _names_told(source, target, names, friends):
    theirs = [friend.strip() for friend in friends if friend.strip()]
    story = _wording(source, target).story.format(spelled=", ".join(f"{name.spelled[source]} = {name.spelled[target]}" for name in names)) if names else ""
    return story + (FRIENDS.format(friends=", ".join(theirs)) if theirs else "")


def asked_whether_same(said, line, source, target, names, friends):
    """(state, questions) for the model that checks: whether the line says what she said."""
    languages = {"source": LANGUAGES[source].name, "target": LANGUAGES[target].name}
    state = BETWEEN_FRIENDS.format(**languages, names=_names_told(source, target, names, friends))
    return state, {"same": yes_or_no(SAYS_THE_SAME.format(**languages, said=said, line=line))}


# What code sees wrong with it.


def fault_of(line, said, source, target, names, friends):
    """What code sees wrong with a line, without its words, or None. A name of the story that stands only in the line is nothing wrong: it was misheard, and put right."""
    line = JOINERS.sub("", line or "").strip()
    if not line:
        return "nothing"
    if "\n" in line or (re.search(r":(?!\d)", line) and ":" not in said):
        return "a heading"
    if _in_quotes(line) and not _in_quotes(said.strip()):
        return "quotation marks"
    theirs, hers = scripts_in(_without(friends, line)), scripts_in(_without(friends, said))
    if theirs - {script_of(target)} - (hers - {script_of(source)}):
        return "another script"
    if script_of(source) in hers and (script_of(target) not in theirs or " ".join(line.split()) == " ".join(said.split())):
        return "not put into it"
    if _gives_back(line, _wording(source, target).task):
        return "the task"
    there = names_of_the_story(said, {source, ENGLISH}).intersection(names)
    if not there <= names_of_the_story(line, {target}):
        return "names"
    if len(line) > _longest(said):
        return "too long"
    return None


def _longest(said):
    return TIMES_AS_LONG * len(said) + LETTERS_MORE


def _in_quotes(text):
    return text[0] in "\"“'‘" and text[-1] in "\"”'’"


def _without(friends, text):
    """The text without the friends' names as they were typed."""
    text = JOINERS.sub("", text)
    for friend in friends:
        if friend.strip():
            text = re.sub(as_a_word(friend), " ", text)
    return text


def _gives_back(line, task):
    words, task = _plain(line), f" {' '.join(_plain(task.format(source='', target='', english='', names='')))} "
    return any(f" {' '.join(words[start : start + A_RUN])} " in task for start in range(len(words) - A_RUN + 1))


def _plain(text):
    return re.findall(r"\w+", text.casefold())


# The tries, and the time.


async def put_across(said, source, target, names, friends, until, requests, words=(), checked=False):
    """What was said in the language `source`, in the language `target`; or None if it did not come right in two requests, not by `until` (by the loop's clock), or
    cannot be paid. `names`, `friends`, `words`: see `asked_to_put_across`. `requests`: a `worker.discussion.requests.Requests`. `checked`: a second model
    must find that both say the same; only the measure asks for that. Raises nothing for what goes wrong."""
    asked, most_out = asked_to_put_across(said, source, target, names, friends, words), BYTES_A_LETTER * _longest(said)

    async def one_try():
        line = await requests.line(asked, most_out, SILENT)
        fault = fault_of(line, said, source, target, names, friends)
        if fault is None and checked:
            looks = await requests.look(*asked_whether_same(said, line, source, target, names, friends), SILENT)
            fault = None if looks["same"].noul >= SAME else "it says something else"
        return line, fault

    for _ in range(TRIES):
        if now() >= until:
            return None
        try:
            line, fault = await asyncio.wait_for(one_try(), until - now())
        except OutOfMoney:
            log.info("what was said was not put into %s: the money limit is reached", target)
            return None
        except Exception as problem:  # its text may hold her words, so only its kind is logged
            fault = type(problem).__name__
            if isinstance(problem, NotTaken):
                await asyncio.sleep(max(0.0, min(TOO_MANY, until - now())))
        if fault is None:
            return line
        log.info("what was said did not come right into %s: %s", target, fault)
    return None
