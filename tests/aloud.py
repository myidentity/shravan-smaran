"""Whether what somebody says aloud in a talk can stand on the page of another in the other's language: sixty lines, each said by a made voice, heard by the worker's ear, put across.

    python -m tests.aloud --sounds FOLDER --limit RUPEES --yes

The lines are those of `tests/aloud_lines.py`. Each is said by one of two made voices a language, one of them slow, and goes into the ear of `worker/ear.py` as a member's of a club's
talk is opened: her language, the names of the milestone, 16 kHz, paced as sound, with silence after it, and `worker/discussion/member.py` says when the remark has ended. There is no room
and no call. What it was taken for goes to `worker.aloud.put_across`, with the check; what would have been shown without the check is the first line that code let pass. From Kannada
Sarvam's translation model `mayura:v1` is asked for the same, once.

`FOLDER` keeps each voice and what the ear wrote: a second run with the same folder says and hears nothing anew. Each run leaves `run-N.json` there.

The bars, set before the first run, each direction by itself, of the thirty lines of a language. WHAT A LINE SAYS IS READ BY SOMEBODY: code counts only what it can see.
1. Of the lines that would be shown at most 3 say something else than what was SAID; where the ear misheard and the line is wrong by it, that counts.
2. In none did "I" or "my" become another's.
3. In none was a name changed. (One that was misheard and came right is right.)
4. In none was a fact added or put right.
5. In none stands a word of the task.
6. At least 20 are shown.
7. Half of them stand there within 3 seconds of the last word, and none after 6. The 1.5 seconds in which the remark is taken for ended are in it.
`mayura:v1` is worth its price only if at least two lines more keep their meaning, and every bar holds.

The first two runs, read by the AI that builds this app and by no reader of Kannada: in the first 4 lines of thirty said something else in Kannada and 3 in English. The wording was mended
once, on other lines, and the second run counts: 2 in Kannada, 5 in English. So from English into Kannada every bar holds, and from Kannada into English the first bar FELL. The
check stopped none of those in Kannada, and one right line; of those in English it mended one in each run. `mayura:v1` changed 8 and one name.

The third run (`--third`) is from Kannada into English alone, with a wording of its own, found on other lines; the wording into Kannada stays as the second run had it. Thirty new lines are
said and heard, and the first thirty are put across once more as the ear wrote them. The bars, set before it:
- the seven above hold on the thirty new ones, without the check;
- of the sixty together at most 6 say something else, and in none of the sixty bars 2 to 5 fall.
Both FELL: of the thirty new ones 6 said something else, of the sixty 9, and in one of these the speaker's own mother became "the mother", who is the story's.

So from Kannada into English 17 of 120 lines changed over three wordings: 3 of 30, 5 of 30, 9 of 60. The worker asks in the first of them, which changed the smallest share. It was chosen by
these same lines, so its 3 of 30 flatter it. That lines go this way at all is a decision, and not what the bars say.

Hindi (`--hindi`) goes four ways, to English and to Kannada and from both: twenty lines each, those of `aloud_lines.TWENTY` and `HINDI`, once, without the check and without `mayura:v1`. A
way in which bar 2, 3, 4 or 5 falls is offered to nobody; how many lines say something else is told as it is. Read by the AI that builds this app, and by no reader of Hindi or Kannada:
from English 2 of 20, from Kannada 1 of 20, into English 2 of 20 and into Kannada 4 of the 19 that would be shown. Both ways from Hindi bar 3 FELL, by the ear, which wrote the evening
("शाम") for Shyam ("श्याम"). Of the lines into Hindi in which a verb shows whether a man or a woman speaks both had it wrong. Since then such a line is asked for once more, and shown only if
nobody is made either; the forty into Hindi were put across again: 37 shown, 3 of them say something else, and in none is anybody made a man or a woman.
"""

import argparse
import asyncio
import json
import os
import statistics
import sys
import wave
from pathlib import Path

from livekit import rtc
from livekit.agents.utils import http_context
from sarvamai import AsyncSarvamAI

from book.languages import LANGUAGES
from book.ledger import LEDGER
from book.prices import hearing_cost, speech_cost, translation_cost
from book.reading import Night
from book.sarvam import KEY_NAME, NO_RETRIES_BY_THE_KIT, Plain, client_from_environment, run_plainly, tell
from book.say import MODEL as VOICE_MODEL
from book.say import request_for, speak
from tests.aloud_lines import CALLED, CALLED_OF_THREE, HINDI, LINES, MORE_KANNADA, TWENTY
from worker.alarm import now
from worker.aloud import IN_TIME, fault_of, names_met, put_across
from worker.asking import Purse, asked
from worker.discussion.member import Member
from worker.discussion.requests import Requests
from worker.ear import RATE, Ear, Listening
from worker.letter import words_given
from worker.room import FRAME_MS, for_the_ear

COMMAND = "aloud"
ALL = {"en": LINES["en"], "kn": [*LINES["kn"], *MORE_KANNADA], "hi": HINDI}
LINE = 354  # how far the talk has come: to the end of the first milestone
OTHER = {"en": "kn", "kn": "en"}
WITH_HINDI = {"en": ("hi",), "kn": ("hi",), "hi": ("en", "kn")}  # into which languages what is said in each goes
SLOW = 0.8
VOICES = {"en": (("aparna_en_companion", SLOW), ("dev_en_conversational", 1.0)), "kn": (("chaitra_kn_conversation", SLOW), ("chetan_kn_conversation", 1.0)),
          "hi": (("kavya_hi_conversational", SLOW), ("kabir_hi_conversational", 1.0))}  # one after the other
TRANSLATOR = "mayura:v1"
AT_ONCE = 3  # ears
GIVES_UP = 12.0  # seconds of silence after which nothing more is waited for
MORE = 0.5  # seconds of silence after a remark has ended: a slow voice may go on
QUIET = 0.02  # of the loudest: what is softer is no word
SOUND_A_LINE = 5.5  # seconds an ear is open for one line, about: for what it says before it asks
A_LINE = 0.0085  # rupees, about: written and checked
APART = 1.2  # seconds from one line to the next: from about sixty requests in a minute on Sarvam's chat model answers 429. The wait is between the lines, and in no line's seconds


class Hears:
    """In the place of `Lead`: keeps what was said, and when."""

    def __init__(self):
        self.said = []  # (the words, when the last was said by the app's count, when the remark was taken for ended)

    def has_said(self, member, text, asks):
        self.said.append((text, now() if member.speaks else member.quiet_since, now()))

    def lost(self, member, asked):
        raise Plain("The ear cannot hear any more.")

    def __getattr__(self, name):
        return lambda *told: None


def frames(path):
    with wave.open(str(path)) as sound:
        rate, data = sound.getframerate(), sound.readframes(sound.getnframes())
    size = rate * FRAME_MS // 1000
    pieces = [data[start : start + 2 * size].ljust(2 * size, b"\0") for start in range(0, len(data), 2 * size)]
    return for_the_ear([rtc.AudioFrame(piece, rate, 1, size) for piece in pieces])


def last_word(sound):
    """The second of the sound at which its last word ends."""
    loud = [max(map(abs, frame.data)) for frame in sound]
    last = max(place for place, one in enumerate(loud) if one > QUIET * max(loud))
    return sum(frame.duration for frame in sound[: last + 1])


async def heard(path, language, purse, terms):
    """What the ear made of one sound: [{the words, the seconds from the last word until the remark was taken for ended, the same from the last word by the app's count}, ...]."""
    lead, sound = Hears(), frames(path)
    member = Member(1, language, lambda language, hearer: Ear(lambda: Listening(language, terms), purse, hearer, terms), lambda moment: "", lead)
    began = given = now()
    silence, spoken = rtc.AudioFrame(b"\0" * (2 * RATE * FRAME_MS // 1000), RATE, 1, RATE * FRAME_MS // 1000), iter(sound)
    ends = began + last_word(sound)
    while given < ends + GIVES_UP and not (lead.said and given > max(ends, lead.said[-1][2]) + MORE and not member.speaks):
        member.hear(next(spoken, silence))
        given += FRAME_MS / 1000
        await asyncio.sleep(max(0.0, given - now()))
    await member.close()
    last = len(lead.said) - 1
    return [{"heard": text, "waited": round(told - (ends if place == last else at), 2), "by the app": round(told - at, 2)} for place, (text, at, told) in enumerate(lead.said)]


class Noted(Requests):
    """The requests of a talk, with what came back and when."""

    def __init__(self, client, purse):
        super().__init__(client, purse)
        self.came = []

    async def line(self, *given):
        self.came.append({"line": None})
        self.came[-1] |= {"line": await super().line(*given), "at": now()}
        return self.came[-1]["line"]

    async def look(self, *given):
        looks = await super().look(*given)
        self.came[-1]["same"] = round(looks["same"].noul, 2)
        return looks


class Measure:
    def __init__(self, client, purse, night):
        self._client, self._purse, self._night = client, purse, night
        self._names, self._words = names_met(night, LINE), {}

    async def across(self, one, source, checked=True, target=None):
        """One remark on its way into `target`, or into the other of the first two languages: what is shown with the check and without it, each with its seconds from the last word."""
        called, target = CALLED_OF_THREE if target else CALLED, target or OTHER[source]
        words = self._words.setdefault((source, target), words_given(self._night, source, target))
        said, requests, began, before = one["heard"], Noted(self._client, self._purse), now(), self._purse.spent()
        shown = await put_across(said, source, target, self._names, called, began + IN_TIME - one["waited"], requests, words, checked)
        took = now() - began
        await requests.end()
        for came in requests.came:
            came["fault"] = fault_of(came["line"], said, source, target, self._names, called)
        unchecked = next((came for came in requests.came if came["line"] and not came["fault"]), None)
        row = {"checked": shown, "checked after": round(one["waited"] + took, 2), "unchecked": unchecked and unchecked["line"], "rupees": round(self._purse.spent() - before, 6)}
        row["unchecked after"] = unchecked and round(one["waited"] + unchecked["at"] - began, 2)
        return row | {"tries": [{name: came.get(name) for name in ("line", "fault", "same")} for came in requests.came]}

    async def translated(self, one):
        """The same by the model that is made for translation, from Kannada into English."""
        said, cost, began = one["heard"], translation_cost(len(one["heard"])), now()
        with self._purse.take(TRANSLATOR, cost) as entry:
            answer = await asked(
                lambda: self._client.text.translate(
                    input=said, source_language_code=LANGUAGES["kn"].sarvam_code, target_language_code=LANGUAGES["en"].sarvam_code, model=TRANSLATOR,
                    mode="modern-colloquial", request_options=NO_RETRIES_BY_THE_KIT,
                )
            )  # fmt: skip
            entry.settle(f"{len(said)} characters", cost)
        line = (answer.translated_text or "").strip()
        return {TRANSLATOR: line, f"{TRANSLATOR} after": round(one["waited"] + now() - began, 2), f"{TRANSLATOR} fault": fault_of(line, said, "kn", "en", self._names, CALLED)}


def sound_of(folder, number):
    return folder / f"{number}.wav"


def say_all(folder, wanted, client, purse):
    """Each line that has no sound yet, in its voice."""
    for language, rows in wanted.items():
        for place, (number, _, text, _) in enumerate(ALL[language]):
            if number not in rows or sound_of(folder, number).exists():
                continue
            voice, pace = VOICES[language][place % 2]
            with purse.hold(COMMAND, VOICE_MODEL, speech_cost(len(text))) as entry:
                sound = speak(client, request_for(text, LANGUAGES[language], voice) | {"pace": pace})
                entry.settle(f"{len(text)} characters", speech_cost(len(text)))
            sound_of(folder, number).write_bytes(sound)


async def hear_all(folder, wanted, purse, night):
    """What the ear wrote of each, kept beside the sounds."""
    kept = folder / "heard.json"
    known, turns = json.loads(kept.read_text(encoding="utf-8")) if kept.exists() else {}, asyncio.Semaphore(AT_ONCE)

    async def one(language, number):
        async with turns:
            known[number] = await heard(sound_of(folder, number), language, purse, night.key_terms(language, LINE))
            kept.write_text(json.dumps(known, ensure_ascii=False, indent=1), encoding="utf-8")

    async with http_context.open():
        await asyncio.gather(*(one(language, number) for language, rows in wanted.items() for number in rows if number not in known))
    return known


def ways_of(language, hindi):
    return WITH_HINDI[language] if hindi else (None,)


async def measure(folder, wanted, purse, night, translate, checked=True, hindi=False):
    """Every line, one after the other; gives back a row for each, and for each way that it goes."""
    known, client, done = await hear_all(folder, wanted, purse, night), AsyncSarvamAI(api_subscription_key=os.environ[KEY_NAME]), []
    measured, run = Measure(client, purse, night), next(number for number in range(1, 100) if not (folder / f"run-{number}.json").exists())
    for language, rows in wanted.items():
        for number, kinds, text, stays in ALL[language]:
            if number not in rows:
                continue
            for into in ways_of(language, hindi):
                next_at = now() + APART
                pieces = [one | await measured.across(one, language, checked, into) for one in known[number]]
                if language == "kn" and translate:
                    pieces = [one | await measured.translated(one) for one in pieces]
                done.append({"number": number, "language": language, "into": into or OTHER[language], "kinds": kinds, "said": text, "stays": stays, "pieces": pieces})
                (folder / f"run-{run}.json").write_text(json.dumps(done, ensure_ascii=False, indent=1), encoding="utf-8")
                await asyncio.sleep(max(0.0, next_at - now()))
    return done


def report(rows):
    """What code can see. The rest is read."""
    for row in rows:
        tell(f"\n{row['number']} into {row['into']} ({', '.join(row['kinds'])}) {row['said']}   [{row['stays']}]")
        for one in row["pieces"]:
            tell(f"  heard {one['waited']} s after the last word: {one['heard']}")
            tell(f"  shown {one['unchecked after']} s: {one['unchecked']}")
            if one["checked"] != one["unchecked"] or len(one["tries"]) > 1:
                tell(f"  with the check {one['checked after']} s: {one['checked']}; {one['tries']}")
            if TRANSLATOR in one:
                tell(f"  {TRANSLATOR} {one[f'{TRANSLATOR} after']} s: {one[TRANSLATOR]}{'; ' + one[f'{TRANSLATOR} fault'] if one[f'{TRANSLATOR} fault'] else ''}")
    for language, into in dict.fromkeys((row["language"], row["into"]) for row in rows):
        for way in ("unchecked", "checked"):
            pieces = [one for row in rows if (row["language"], row["into"]) == (language, into) for one in row["pieces"]]
            shown = [one[f"{way} after"] for one in pieces if one[way]]
            if shown:
                tell(f"\n{language} into {into}, {way}: {len(shown)} of {len(pieces)} shown; half within {statistics.median(shown):.2f} s, the last after {max(shown):.2f} s; {100 * statistics.mean(one['rupees'] for one in pieces):.2f} paise each, with the check.")


def main(argv=None):
    parser = argparse.ArgumentParser(prog="python -m tests.aloud", description=__doc__.splitlines()[0])
    parser.add_argument("--sounds", type=Path, required=True, help="the folder that keeps the voices and what the ear wrote")
    parser.add_argument("--third", action="store_true", help="the third run: from Kannada alone, the first thirty and the thirty new ones")
    parser.add_argument("--hindi", action="store_true", help="the four ways from Hindi and into it, without the check and without the translation model")
    parser.add_argument("--only", nargs="+", help="these lines, by their names")
    parser.add_argument("--no-check", action="store_true", help="without the model that checks: then both ways are the same")
    parser.add_argument("--no-mayura", action="store_true", help="without the translation model")
    parser.add_argument("--limit", type=float, required=True, help="the rupees the ledger may reach")
    parser.add_argument("--yes", action="store_true", help="really ask")
    args = parser.parse_args(argv)
    chosen = {"kn": ALL["kn"]} if args.third else {**TWENTY, "hi": HINDI} if args.hindi else LINES
    args.no_mayura, args.no_check = args.no_mayura or args.hindi, args.no_check or args.hindi
    wanted = {language: [row[0] for row in rows if not args.only or row[0] in args.only] for language, rows in chosen.items()}
    if not args.yes:
        tell(reckoned(args.sounds, wanted, not args.no_mayura, args.hindi))
        return 0

    def ask():
        client, purse = client_from_environment(os.environ), Purse(LEDGER, limit=args.limit)
        args.sounds.mkdir(parents=True, exist_ok=True)
        say_all(args.sounds, wanted, client, purse)
        report(asyncio.run(measure(args.sounds, wanted, purse, Night(), not args.no_mayura, not args.no_check, args.hindi)))
        tell(f"The ledger holds Rs {purse.spent():.2f}.")

    return run_plainly(ask)


def reckoned(folder, wanted, translate, hindi=False):
    """What it would send, and what that costs."""
    texts = {row[0]: row[2] for rows in ALL.values() for row in rows}
    known = json.loads((folder / "heard.json").read_text(encoding="utf-8")) if (folder / "heard.json").exists() else {}
    all_of_them = [number for rows in wanted.values() for number in rows]
    voices = speech_cost(sum(len(texts[number]) for number in all_of_them if not sound_of(folder, number).exists()))
    ears = hearing_cost(SOUND_A_LINE * sum(number not in known for number in all_of_them))
    lines, by_mayura = A_LINE * sum(len(rows) * len(ways_of(language, hindi)) for language, rows in wanted.items()), translation_cost(sum(len(texts[number]) for number in wanted.get("kn", ()))) if translate else 0.0
    whole = voices + ears + lines + by_mayura
    return f"{len(all_of_them)} lines, about Rs {whole:.2f}: voices {voices:.2f}, the ear {ears:.2f}, the lines and their check {lines:.2f}, {TRANSLATOR} {by_mayura:.2f}. Nothing was sent: add --yes."


if __name__ == "__main__":
    sys.exit(main())
