"""Find the names of a night and spell each in the eight scripts; the result is `names.json`, one file for the whole book.

    python -m book.find_names --find  --yes    a model lists the names it sees in Night One (`--night 2`: in Night Two); prints them
    python -m book.find_names --spell --yes    a model spells each name of `names.mr.tsv` that `names.json` does not have yet

Both cost; without --yes they send nothing and show the count and the cost. Between the two steps the list is looked
over against the Marathi text and kept in `names.mr.tsv`: names that were missed go in, ordinary words go out. It
also says how a name stands in the text where an ending changes it, and in which lines the same letters are an
ordinary word. A spelling is not changed by hand (one was, and the README beside the names says which): code refuses one
in another script or with other consonants, and the model is asked again. What is spelled in `names.json` stays as it
is: a name has one spelling in all nights.
"""

import argparse
import json
import os
import re
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from dataclasses import replace
from pathlib import Path

from book.checks import AS_TAMIL_WRITES, in_devanagari
from book.cut import FOLDER
from book.languages import LANGUAGES, foreign_letter, has_own_letter
from book.ledger import DATA, Ledger, add_limit_argument
from book.names import LETTERS, NAMES_FILE, Name, load_names, save_names
from book.night import add_night_argument, lines_in, lines_of_the_book, write_json
from book.prices import rupees, sarvam_105b_cost
from book.prompts import row_form
from book.rows import MOST_GOES_AGAIN, Refused, as_rows, ask_until_good, batches
from book.sarvam import Plain, client_from_environment, run_plainly, tell
from book.text import MODEL, NOT_THINKING, THINKING, chat

LISTED = FOLDER / "names.mr.tsv"

SCRIPTS = [code for code in LANGUAGES if code != "mr"]
KINDS = "person, god, place, custom, festival, community, office, book"
LINES_AT_ONCE = 30
NAMES_AT_ONCE = 20
REQUESTS_AT_ONCE = 6
MOST_LETTERS_CHANGED = 2  # an ending can change the last letters of a name
USUAL_TOKENS_IN, USUAL_TOKENS_OUT = 1000, 300  # one request, for the estimate

FIND = (
    "You are given numbered lines of a Marathi book. List every proper name in them, and every word for a custom, "
    f"a community or an office that a translator would keep and not translate. Kinds: {KINDS}. "
    "Leave out ordinary words. One row for each name and nothing else: the name in Marathi in its basic form, "
    "without any ending, then a tab, then its kind."
)


def spell_task(language, numbers):
    tongue = LANGUAGES[language]
    plain = " Write it as English books about India do (Rao, not Rav), in plain letters without accents, the first a capital." if language == "en" else ""
    return (
        f"You are given names from a Marathi book, each with its number. Write each in {tongue.name}, in the "
        f"{tongue.script_name} script, so that a reader of {tongue.name} says it as it is said in Marathi. "
        "Every one is a name here, also where the same letters are an ordinary word: भाऊ is what a man is called, not "
        f"'brother'. Never translate a name.{plain} A row is the number, a tab and the name. {row_form(numbers)}"
    )


def _stands_in(name, lines):
    """Whether a word of the text begins with `name`, its last two letters given up if need be."""
    least = max(len(name) - MOST_LETTERS_CHANGED, 2)
    return re.search(f"(?<![{LETTERS}]){re.escape(name[:least])}", "\n".join(lines.values())) is not None


def listed(path, lines):
    """The looked-over list, as Names that are spelled in Marathi only so far."""
    names = []
    for row in path.read_text(encoding="utf-8").splitlines()[1:]:
        name, kind, forms, not_in = (cell.strip() for cell in row.split("\t"))
        stands_as = tuple(form.strip() for form in forms.split(",")) if forms else (name,)
        for form in stands_as:
            if not re.search(f"(?<![{LETTERS}]){re.escape(form)}", "\n".join(lines.values())):
                raise Plain(f"{form} is in {path.name} but begins no word of the text.")
        names.append(Name({"mr": name}, stands_as, tuple(int(n) for n in not_in.split(",") if n), kind))
    return names


# Consonants that one language writes for another without the name becoming a different one. Vowels, nasals and the
# glides (य, व) are left out of the comparison: languages differ in them too much.
SAME_CONSONANT = str.maketrans("ळऴषशऱ", "ललससर")
CONSONANTS_COMPARED = re.compile("[क-घच-झट-ढत-धप-भरलसह]")


# For English: the plain letters a Marathi consonant is written with. H, V, W and Y are left out of the comparison.
IN_ENGLISH = {
    "क": "k", "ख": "k", "ग": "g", "घ": "g", "च": "c", "छ": "c", "ज": "j", "झ": "j", "ट": "t", "ठ": "t", "ड": "d",
    "ढ": "d", "ण": "n", "त": "t", "थ": "t", "द": "d", "ध": "d", "न": "n", "ं": "n", "प": "p", "फ": "p", "ब": "b",
    "भ": "b", "म": "n", "र": "r", "ऱ": "r", "ृ": "r", "ल": "l", "ळ": "l", "श": "s", "ष": "s", "स": "s",
}  # fmt: skip


# A name that ends in one bare consonant after a vowel (खोत, not धर्म) is said without an A at its end.
ENDS_IN_A_BARE_CONSONANT = re.compile("[^\u094d][क-ह]$")


GNYA, WAYS_TO_SAY_IT = "ज्ञ", ("द्न", "ज्न", "ग")  # Dnyanoba, as Marathi says it; Jnanoba; Gyanoba


def _same_in_english(name, spelling):
    """Whether an English spelling has the name's consonants; an N more or less before another consonant may be."""
    ours = "".join(letter for letter in spelling.lower().replace("m", "n") if letter in "kgcjtdnpbrls")
    inner = re.compile("n(?=[^n])")
    for way in WAYS_TO_SAY_IT:
        theirs = "".join(IN_ENGLISH.get(letter, "") for letter in name.replace(GNYA, way))
        if ours == theirs or inner.sub("", ours) == inner.sub("", theirs):
            return True
    return False


def _consonants(word, language, flap="ड"):
    """The consonants of a word in any script, as Devanagari; a dotted ड is a flap, written for ड and for र alike."""
    letters = in_devanagari(word, language).replace("ड\u093c", flap).replace("\u095c", flap)
    letters = letters.translate(SAME_CONSONANT).replace("ृ", "र").replace(GNYA, "ञ")
    if language == "ta":
        letters = letters.translate(AS_TAMIL_WRITES).replace("स", "च")  # ச is written for C and for S
    if language == "bn":  # Bengali writes ব or ভ for व, জ for य, and one letter, ং, for ng
        letters = re.sub("[जबभ]|(?<=ं)ग|ङ्ग", "", letters)
    return "".join(CONSONANTS_COMPARED.findall(letters))


def spelling_fault(name, spelling, language):
    """What is wrong with one spelling of a Marathi name, or None."""
    tongue = LANGUAGES[language]
    latin = language != "en" and any(letter.isascii() and letter.isalpha() for letter in spelling)
    if latin or foreign_letter(spelling, tongue) or not has_own_letter(spelling, tongue):
        return f"it must be written in the {tongue.script_name} script and no other"
    if language == "en":
        if not _same_in_english(name, spelling):
            return f"{spelling} does not have the consonants of {name}"
        if "aa" in spelling.lower() or (ENDS_IN_A_BARE_CONSONANT.search(name) and spelling.endswith("a")):
            return f"{spelling} has an A too many"
    else:
        if _consonants(name, language) not in (_consonants(spelling, language, flap) for flap in "डर"):
            return f"{spelling} does not have the consonants of {name}"
    return None


class Finder:
    def __init__(self, client, ledger, lines, work, sleep=time.sleep, at_once=REQUESTS_AT_ONCE):
        self.client, self.ledger, self.lines, self.sleep, self.at_once = client, ledger, lines, sleep, at_once
        self.work = Path(work)

    def _chat(self, task, request, thinking=NOT_THINKING):
        return chat(self.client, self.ledger, "find_names", task, request, thinking, self.sleep)

    def _all(self, work, pieces):
        with ThreadPoolExecutor(self.at_once) as pool:
            return list(pool.map(work, pieces))

    def _found_in(self, numbers):
        for _ in range(1 + MOST_GOES_AGAIN):
            answer = self._chat(FIND, as_rows(self.lines, numbers))
            if answer is not None:
                return answer
        raise Plain(f"The names of lines {numbers[0]} to {numbers[-1]} were not found: each answer was cut off.")

    def find(self):
        """{name: kind}, in the book's order; what does not stand in the text is dropped."""
        found = {}
        for answer in self._all(self._found_in, batches(self.lines, LINES_AT_ONCE)):
            for row in answer.splitlines():
                name, _, kind = (part.strip() for part in row.partition("\t"))
                if kind and name not in found and _stands_in(name, self.lines):
                    found[name] = kind
        return found

    def spell(self, names):
        """The names, spelled in every language, one language at a time."""
        numbered = dict(enumerate(names, start=1))
        asked = {number: name.spelled["mr"] for number, name in numbered.items()}

        def spelled(language):
            def fault_of(number, spelling):
                return spelling_fault(numbered[number].spelled["mr"], spelling, language)

            def ask_for(todo, faults):
                request = as_rows(asked, todo) + _why(faults)
                return self._chat(spell_task(language, todo), request, THINKING if faults else NOT_THINKING)

            path = self.work / f"{language}.json"  # what is spelled already is kept, and not paid for again
            kept = json.loads(path.read_text(encoding="utf-8")) if path.exists() else {}
            kept = {name: spelling for name, spelling in kept.items() if not spelling_fault(name, spelling, language)}
            for numbers in batches([n for n in numbered if asked[n] not in kept], NAMES_AT_ONCE):
                try:
                    made, refused = ask_until_good(ask_for, numbers, fault_of), None
                except Refused as stopped:
                    made, refused = stopped.good, stopped
                kept |= {asked[number]: spelling for number, spelling in made.items()}
                write_json(path, kept)
                if refused:
                    raise refused
            return {number: kept[asked[number]] for number in numbered}

        by_language = dict(zip(SCRIPTS, self._all(spelled, SCRIPTS)))
        return [
            Name(
                name.spelled | {language: by_language[language][number] for language in SCRIPTS},
                name.stands_as,
                name.not_in,
                name.kind,
            )
            for number, name in numbered.items()
        ]


def _why(faults):
    return "".join(f"\n(Your last answer for {number} was refused: {fault}.)" for number, fault in faults.items())


def _with_what_is_spelled(names, kept):
    """The list's names, those of the names file with their spellings; refused if one of these is not in the list, or it would be lost."""
    spelled = {name.spelled["mr"]: name.spelled for name in kept}
    lost = [mr for mr in spelled if mr not in {name.spelled["mr"] for name in names}]
    if lost:
        raise Plain(f"{', '.join(lost)} is in {NAMES_FILE.name} but not in {LISTED.name}: put it back into the list.")
    return [replace(name, spelled=spelled.get(name.spelled["mr"], name.spelled)) for name in names]


def _find(lines, start):
    requests = len(batches(lines, LINES_AT_ONCE))
    if finder := start(requests, f"finding the names in {len(lines)} lines", lines):
        for name, kind in finder.find().items():
            print(f"{name}\t{kind}")


def _spell(start):
    lines = lines_of_the_book("mr")
    names = _with_what_is_spelled(listed(LISTED, lines), load_names(NAMES_FILE) if NAMES_FILE.exists() else [])
    new = [name for name in names if len(name.spelled) == 1]
    if not new:
        tell(f"Every name of {LISTED.name} is spelled already. Nothing was sent.")
        return
    if finder := start(len(SCRIPTS) * len(batches(new, NAMES_AT_ONCE)), f"spelling {len(new)} names", lines):
        made = {name.spelled["mr"]: name for name in finder.spell(new)}
        save_names([made.get(name.spelled["mr"], name) for name in names], NAMES_FILE)
        tell(f"{NAMES_FILE.name}: {len(names)} names, {len(new)} of them new.")


def _find_names(args, env, make_client, data):
    ledger = Ledger(data / "ledger.jsonl", args.limit)
    before = ledger.spent()

    def start(requests, what, lines):
        """Says what it costs; gives the finder, or None where nothing is to be sent."""
        usual = requests * sarvam_105b_cost(USUAL_TOKENS_IN, USUAL_TOKENS_OUT)
        tell(f"{what}: about {requests} requests to {MODEL}, about {rupees(usual)}.")
        if not args.yes:
            tell("Nothing was sent. Add --yes to send it.")
            return None
        ledger.check(usual)
        return Finder(make_client(env), ledger, lines, data / "names")

    _find(lines_in("mr", night=args.night), start) if args.find else _spell(start)
    if args.yes:
        tell(f"This run cost Rs {ledger.spent() - before:.2f}.")


def main(argv=None, env=None, make_client=client_from_environment, data=DATA):
    parser = argparse.ArgumentParser(prog="python -m book.find_names", description="Find and spell the names of the book.")
    step = parser.add_mutually_exclusive_group(required=True)
    step.add_argument("--find", action="store_true", help="list the names a model sees in the text")
    step.add_argument("--spell", action="store_true", help=f"spell the names of {LISTED.name} that {NAMES_FILE.name} does not have yet, in every language")
    add_night_argument(parser)
    add_limit_argument(parser)
    args = parser.parse_args(argv)
    env = os.environ if env is None else env
    return run_plainly(lambda: _find_names(args, env, make_client, Path(data)))


if __name__ == "__main__":
    sys.exit(main())
