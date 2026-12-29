"""How often Svaram puts each turn right, by the code that a talk uses, with all that has been said before it in the evening."""

import asyncio

from worker.asking import OutOfMoney
from worker.discussion.facts import CLAIM_ASKED, Facts, puts_right
from worker.discussion.requests import Requests
from worker.discussion.told import told_here
from worker.handover import REMARK, Said, Talk

TIMES = 5
AT_ONCE = 1  # turns: each asks three things at the same moment, and Sarvam refuses the sixth


async def how_often(turns, languages, night, client, purse, times):
    """[{turn, language, times, put_right, settled_by: the lines, failed}], one for each turn and language. It is not said which should be which."""
    rows, taking_turns = [], asyncio.Semaphore(AT_ONCE)
    for turn in turns:
        for language in languages:
            looks = await asyncio.gather(*(_look(turn, language, night, client, purse, taking_turns) for _ in range(times)))
            lines = [line for line in looks if type(line) is int]
            rows.append({
                "turn": turn.number, "who": turn.who, "language": language, "said": turn.said[language], "times": times, "put_right": len(lines),
                "settled_by": sorted(set(lines)), "failed": sum(1 for line in looks if line == "failed"),
            })  # fmt: skip
    return rows


async def _look(turn, language, night, client, purse, taking_turns):
    """The line by which it is put right, None, or "failed"."""
    said = tuple(Said(one.number, one.who, REMARK, one.said["en"]) for one in night.evening().turns if one.number <= turn.number)
    async with taking_turns:
        requests = Requests(client, purse)
        facts = Facts(requests, night)
        here = told_here(Talk(discussion=0, line=night.last, people=(), said=said), {}, night)
        try:
            way = CLAIM_ASKED[language]
            looks = await facts.looks(here, turn.said["en"], turn.said[language], language, (way,))
            return looks and puts_right(looks, night.last, way)
        except OutOfMoney:
            raise
        except Exception:
            return "failed"
        finally:
            await requests.end()
