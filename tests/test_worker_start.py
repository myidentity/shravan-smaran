"""Starting the worker: what it refuses, the name it answers to, whom it goes to, and that nothing is recorded."""

import asyncio
import os
from types import SimpleNamespace

import pytest

from livekit import rtc
from livekit.agents import JobContext
from livekit.protocol import agent, models

from server.limits import Limits, as_options
from tests.worker_stand_ins import club_in
from worker import visit
from worker.__main__ import main
from worker.visit import no_recording, person_of

ENOUGH = {
    "AGENT_NAME": "entry-test",
    "LIVEKIT_URL": "ws://127.0.0.1:9",
    "LIVEKIT_API_KEY": "key",
    "LIVEKIT_API_SECRET": "a-made-up-secret-that-is-long-enough",
    "SARVAM_API_KEY": "a-made-up-key",
}


def never(*given, **also):
    raise AssertionError("a server was made although it should refuse")


@pytest.mark.parametrize(
    "argv, change, sentence",
    [
        ([], {}, "--limit"),
        (["--limit", "many"], {}, "--limit"),
        (["--limit", "0"], {}, "--limit"),
        (["--limit", "nan"], {}, "--limit"),
        (["--limit", "5"], {"AGENT_NAME": None}, "AGENT_NAME"),
        (["--limit", "5"], {"AGENT_NAME": "somebody"}, "AGENT_NAME"),
        (["--limit", "5"], {"AGENT_NAME": "entry-"}, "AGENT_NAME"),
        (["--limit", "5"], {"LIVEKIT_URL": None}, "LIVEKIT_URL"),
        (["--limit", "5"], {"SARVAM_API_KEY": None}, "SARVAM_API_KEY"),
    ],
)
def test_it_refuses_in_one_plain_sentence_before_anything_connects(capsys, argv, change, sentence):
    env = {name: value for name, value in (ENOUGH | change).items() if value}
    assert main(argv, env, never) == 1
    told = capsys.readouterr()
    assert told.out == "" and len(told.err.strip().splitlines()) == 1 and sentence in told.err


def test_it_answers_to_its_name_only_and_hands_on_the_limits_and_the_file(tmp_path, monkeypatch):
    made = []

    async def run(server):
        made.append(server)

    monkeypatch.setenv("LIVEKIT_AGENT_NAME_OVERRIDE", "somebody-else")
    for name in ("WORKER_LIMIT", "WORKER_LIMITS", "WORKER_DB", "LIVEKIT_AGENTS_PRELOAD_LOCAL_INFERENCE"):
        monkeypatch.setenv(name, "before")
    limits = Limits(rupees_a_person=3.0, typed_in_turn=7)
    assert main(["--limit", "12.5", "--db", str(tmp_path / "club.db"), *as_options(limits)], ENOUGH, run) == 0
    assert visit.limits() == limits
    server = made[0]
    assert server._agent_name == "entry-test"
    assert (server._num_idle_processes, server._port, server._host) == (1, 0, "127.0.0.1")
    assert os.environ["LIVEKIT_AGENTS_PRELOAD_LOCAL_INFERENCE"] == "0"
    assert os.environ["WORKER_LIMIT"] == "12.5" and os.environ["WORKER_DB"] == str(tmp_path / "club.db")


@pytest.mark.parametrize(
    "metadata",
    ["", "x", "{}", "[]", "2", '{"person": "2"}', '{"person": true}', '{"person": null}', '{"person": 2.5}'],
)
def test_a_dispatch_without_a_readable_person_names_nobody(metadata):
    assert person_of(metadata) is None


@pytest.mark.parametrize(("option", "made"), [([], []), (["--make-cards"], [5.0])])
def test_cards_are_made_only_when_the_worker_is_told_so(tmp_path, option, made):
    """No page shows them, and each costs money."""
    asked, ran = [], []

    async def maker(db_path, limit, limits):
        asked.append(limit)

    async def run(server):
        await asyncio.sleep(0)
        ran.append(server)

    assert main(["--limit", "5", "--db", str(tmp_path / "club.db"), *option], dict(ENOUGH), run, maker) == 0
    assert asked == made and len(ran) == 1


def test_a_dispatch_names_one_person():
    assert person_of('{"person": 2}') == 2


def job(folder, person, room="entry-7-own-1"):
    """One dispatch as LiveKit hands it to a job, from a project that has recording switched on."""
    dispatch = agent.Job(id="AJ_1", metadata=person, enable_recording=True, room=models.Room(sid="RM_1", name=room))
    url = "wss://made-up.livekit.cloud"
    return SimpleNamespace(accept_arguments=None, job=dispatch, url=url, token="", worker_id="W", fake_job=False)


@pytest.mark.parametrize(
    "metadata, room",
    [
        ("", "entry-7-own-1"),
        ('{"person": 1}', "entry-7-own-2"),
        ('{"person": 99}', "entry-7-own-99"),
        ('{"person": 1}', "entry-8-own-1"),
    ],
)
async def test_a_dispatch_for_nobody_or_to_the_wrong_room_ends(tmp_path, monkeypatch, caplog, metadata, room):
    club_in(tmp_path)
    monkeypatch.setenv("WORKER_DB", str(tmp_path / "club.db"))
    ended = []
    context = SimpleNamespace(
        job=job(tmp_path, metadata, room).job,
        shutdown=lambda reason="": ended.append(reason),
        init_recording=lambda options: None,
        connect=never,
    )
    await visit.visit(context)
    assert len(ended) == 1 and len([record for record in caplog.records if record.name.startswith("worker")]) == 1


@pytest.mark.parametrize("switched_off", [True, False])
async def test_nothing_is_uploaded_also_when_the_project_records(tmp_path, monkeypatch, switched_off):
    """Without a session LiveKit's kit would still send the job's log to its cloud when the job ends."""
    uploads = []
    for name in ("_setup_cloud_tracer", "_upload_session_report"):
        monkeypatch.setattr(f"livekit.agents.job.{name}", lambda name=name, **given: uploads.append(name))
    given = dict(proc=None, room=rtc.EventEmitter(), on_connect=None, on_shutdown=None, inference_executor=None)
    context = JobContext(info=job(tmp_path, '{"person": 1}'), **given)
    context._start_log_buffering()
    if switched_off:
        no_recording(context)
    await context._on_cleanup()
    assert uploads == ([] if switched_off else ["_setup_cloud_tracer"])


def test_a_worker_that_cannot_go_on_says_so_in_one_sentence(capsys, monkeypatch):
    async def fails(self, **how):
        raise RuntimeError("failed to connect to livekit after 16 attempts")

    for name in ("WORKER_LIMIT", "WORKER_LIMITS", "WORKER_DB", "LIVEKIT_AGENTS_PRELOAD_LOCAL_INFERENCE"):
        monkeypatch.setenv(name, "before")
    monkeypatch.setattr("livekit.agents.AgentServer.run", fails)
    assert main(["--limit", "5"], ENOUGH) == 1
    assert capsys.readouterr().err.strip().splitlines()[-1].startswith("The worker stopped by itself (RuntimeError)")
