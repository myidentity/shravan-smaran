"""What somebody says aloud in a talk, on its way onto the page of another who reads another language: what the model that writes is asked, what code sees wrong with what
came, and the two tries that a line has inside its few seconds.

It is of a letter's kind (`worker/letter.py`), not `discussion.texts.INTO_ENGLISH`, which reports to Svaram what was said and turns "I" into "he": the line stays the
speaker's own. A line that does not come right, or not in time, is no line: the others have heard her voice all the same.

Measured on lines that were said (`tests/aloud.py`): from English into Kannada every bar held in the run that counts. From Kannada into English the first bar fell in the run that
counts, and again in a third: about one line in seven says something else. Into Hindi, from either, no grave fault came: 3 of 40 lines said something else, and 3 of 37 after one mend. From
Hindi a name of the story was lost once each way, for the ear had written another word: these two have a wording and are switched on nowhere.
"""

import asyncio
import logging
import re

from book.languages import LANGUAGES
from book.names import JOINERS, LETTERS, load_names
from worker.alarm import now
from worker.aloud_wordings import WORDINGS
from worker.asking import NotTaken, OutOfMoney
from worker.checks import yes_or_no
from worker.discussion.names import IN_THE_STORY
from worker.gender import man_or_woman
from worker.letter import words_in_it
from worker.letters import BYTES_A_LETTER, script_of, scripts_in
from worker.not_met import not_met
from worker.story_names import ENGLISH, as_a_word, names_of_the_story

log = logging.getLogger(__name__)

IN_TIME = 6.0  # seconds from her last word: the talk has gone on
TRIES = 2  # requests to the model that writes, whatever was wrong with the first
SILENT = 2.0  # seconds after which a request counts as failed, so that there is time for the second
TOO_MANY = 0.6  # seconds to wait where Sarvam said that too many came at once
SAME = 0.5
TIMES_AS_LONG, LETTERS_MORE = 2, 40  # what comes may be so much longer than what was said
MADE_UP = "it makes up whether a man or a woman speaks"
SAYS_WHO = re.compile(r"(?<![ಅಇ])ವ[ಳನ](?:ಿದ್ದ|ಾಗ|ಾದ)")  # "ಚಿಕ್ಕವಳಿದ್ದಾಗ": in Kannada a noun can say it, though no verb does with "I"
BOTH_WHOLE = re.compile(r"(?:\S+\s+){1,2}(हूँ|हूं)\s*/\s*(?:\S+\s+){1,2}\1")  # "गया हूँ/गई हूँ": both ends stand there with the word that follows them, and nothing is told
A_RUN = 6  # so many words of the task in a row, and the model has given its instruction back

FRIENDS = "First names of the friends in this talk: {friends}. Where one of them is named, write the name as it stands here, letter for letter, whatever the language.\n"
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


def asked_to_put_across(said, source, target, names, friends, words=()):
    """The messages for the model that writes. `names`: the story's, as `names_met` gives them; `friends`: the first names of the club's people as each was typed;
    `words`: what `letter.words_given` gives."""
    if source == target:
        raise ValueError("what was said is put into another language than its own")
    into = LANGUAGES[target].name
    told, wording = _names_told(source, target, names, friends), WORDINGS[source, target]
    if spelled := words_in_it(said, source, words):
        told += wording.things.format(spelled=", ".join(spelled))
    task = wording.task.format(source=LANGUAGES[source].name, target=into, english=LANGUAGES[ENGLISH].name, names=told)
    messages = [{"role": "system", "content": task}]
    for one, same in wording.examples:
        messages += [{"role": "user", "content": one}, {"role": "assistant", "content": same}]
    return [*messages, {"role": "user", "content": said}]


def _names_told(source, target, names, friends):
    theirs = [friend.strip() for friend in friends if friend.strip()]
    story = WORDINGS[source, target].story.format(spelled=", ".join(f"{name.spelled[source]} = {name.spelled[target]}" for name in names)) if names else ""
    return story + (FRIENDS.format(friends=", ".join(theirs)) if theirs else "")


def asked_whether_same(said, line, source, target, names, friends):
    """(state, questions) for the model that checks: whether the line says what she said."""
    languages = {"source": LANGUAGES[source].name, "target": LANGUAGES[target].name}
    state = BETWEEN_FRIENDS.format(**languages, names=_names_told(source, target, names, friends))
    return state, {"same": yes_or_no(SAYS_THE_SAME.format(**languages, said=said, line=line))}


def _once_more(asked, line, said, source, target):
    """The same messages again, after a line that made up who speaks."""
    told = _makes_up_who_speaks(line, said, source, target)
    return [*asked, {"role": "assistant", "content": line}, {"role": "user", "content": WORDINGS[source, target].once_more.format(told=told)}]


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
    if _gives_back(line, WORDINGS[source, target].task):
        return "the task"
    there = names_of_the_story(said, {source, ENGLISH}).intersection(names)
    if not there <= names_of_the_story(line, {target}):
        return "names"
    if len(line) > _longest(said):
        return "too long"
    if _makes_up_who_speaks(line, said, source, target):
        return MADE_UP
    return None


def _makes_up_who_speaks(line, said, source, target):
    """The words of the line that tell whether a man or a woman speaks, where the speaker's own do not, or None."""
    return man_or_woman(BOTH_WHOLE.sub("", line)) if WORDINGS[source, target].once_more and not (source == "kn" and SAYS_WHO.search(said)) else None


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
    return re.findall(rf"[{LETTERS}]+", text.casefold())


# The tries, and the time.


async def put_across(said, source, target, names, friends, until, requests, words=(), checked=False):
    """What was said in the language `source`, in the language `target`; or None if it did not come right in two requests, not by `until` (by the loop's clock), or
    cannot be paid, and where the pair has no wording: then nothing is asked. `names`, `friends`, `words`: see `asked_to_put_across`. `requests`: a `worker.discussion.requests.Requests`. `checked`: a second model
    must find that both say the same; only the measure asks for that. Raises nothing for what goes wrong."""
    if (source, target) not in WORDINGS:
        return None
    asked, most_out = asked_to_put_across(said, source, target, names, friends, words), BYTES_A_LETTER * _longest(said)

    async def one_try(messages):
        line = await requests.line(messages, most_out, SILENT)
        fault = fault_of(line, said, source, target, names, friends)
        if fault is None and checked:
            looks = await requests.look(*asked_whether_same(said, line, source, target, names, friends), SILENT)
            fault = None if looks["same"].noul >= SAME else "it says something else"
        return line, fault

    messages = asked
    for _ in range(TRIES):
        if now() >= until:
            return None
        try:
            line, fault = await asyncio.wait_for(one_try(messages), until - now())
        except OutOfMoney:
            log.info("what was said was not put into %s: the money limit is reached", target)
            return None
        except Exception as problem:  # its text may hold her words, so only its kind is logged
            fault = type(problem).__name__
            if isinstance(problem, NotTaken):
                await asyncio.sleep(max(0.0, min(TOO_MANY, until - now())))
        if fault is None:
            return line
        messages = _once_more(asked, line, said, source, target) if fault == MADE_UP else asked
        log.info("what was said did not come right into %s: %s", target, fault)
    return None
