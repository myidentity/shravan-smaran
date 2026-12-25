"""Runs the worker as `python -m worker` does, but registered nowhere: with a made-up room open instead.

It is a program of its own, started by a test, because a job runs in a process of its own.
"""

import asyncio
import json
import os
import sys
from pathlib import Path

from livekit.agents.job import JobAcceptArguments, RunningJobInfo
from livekit.protocol import agent, models

from server.db import open_db
from server.settings import club_room, own_room
from tests.worker_discussion_kit import discussion_in
from tests.worker_stand_ins import ANNA, LINK, club_in
from worker.__main__ import main, run_until_told


DISCUSSION = "TEST_DISCUSSION"  # the number of the one whose room is opened; else it is a person's


async def run(server):
    async def open_a_room():
        await asyncio.sleep(0.5)
        name, metadata = own_room(LINK, ANNA), {"person": ANNA}
        if discussion := os.environ.get(DISCUSSION):
            name, metadata = club_room(LINK), {"discussion": int(discussion)}
        room = models.Room(sid="RM_1", name=name)
        job = agent.Job(id="AJ_1", room=room, type=agent.JobType.JT_ROOM, metadata=json.dumps(metadata))
        accepted = JobAcceptArguments(identity="agent", name="", metadata="")
        await server._launch_job(RunningJobInfo(accepted, job, "ws://127.0.0.1:9", "", "W", fake_job=True))

    opening = asyncio.create_task(open_a_room())
    await run_until_told(server, unregistered=True)
    await opening


if __name__ == "__main__":
    file = Path(sys.argv[sys.argv.index("--db") + 1])
    club_in(file.parent)
    if DISCUSSION in os.environ:
        os.environ[DISCUSSION] = str(discussion_in(open_db(file))[1])
    sys.exit(main(sys.argv[1:], os.environ, run))
