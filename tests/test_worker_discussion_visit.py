"""One whole job in the club's room: from the dispatch to the end that stands in the store. LiveKit's room is a stand-in, Sarvam is
made up on this machine; everything in between is the real thing."""

import asyncio
import json
import logging
import sqlite3
from dataclasses import asdict
from types import SimpleNamespace

import pytest

from livekit import rtc

from server.limits import Limits
from server.settings import club_room, own_room
from tests.test_worker_visit import Microphone, Room
from tests.worker_discussion_kit import discussion_in, rows_of
from tests.worker_discussion_sarvam import HID, Sarvam
from tests.worker_discussion_scene import EarStandIn
from tests.worker_made_up_sarvam import SECRET, made_up, until  # noqa: F401 (made_up is a fixture)
from tests.worker_stand_ins import ANNA, BINA, LINK, club_in
from worker import visit
from worker.discussion import visit as discussion_visit


def microphone_of(person, number, sid, went=None):
    publication = SimpleNamespace(
        name=f"talk-{number}", sid=sid, kind=rtc.TrackKind.KIND_AUDIO, audio_features=[],
        set_subscribed=(went if went is not None else []).append,
    )
    a_person = rtc.ParticipantKind.PARTICIPANT_KIND_STANDARD
    return publication, SimpleNamespace(identity=f"p-{person}", kind=a_person, track_publications={sid: publication})


@pytest.fixture
def called(tmp_path, monkeypatch, made_up, made_night):  # noqa: F811
    """What LiveKit hands to the job, with a discussion open in the store."""
    db, room, sarvam = club_in(tmp_path), Room(), Sarvam()
    discussion, number = discussion_in(db)
    monkeypatch.setenv("WORKER_DB", str(tmp_path / "club.db"))
    monkeypatch.setenv("WORKER_LIMIT", "10")
    monkeypatch.setenv("WORKER_LIMITS", json.dumps(asdict(Limits(rupees_a_person=0, rupees_an_address=0))))  # a club has neither
    monkeypatch.setattr(visit, "LEDGER", tmp_path / "ledger.jsonl")
    monkeypatch.setattr(discussion_visit, "Night", lambda offered: made_night)
    monkeypatch.setattr(type(made_night), "key_terms", lambda night, language, line: ["Shyam"])
    monkeypatch.setattr(discussion_visit, "AsyncSarvamAI", lambda api_subscription_key: sarvam)
    monkeypatch.setattr(discussion_visit, "live_sound", lambda track: Microphone())
    callbacks, gone, connected = [], [], []

    async def connect(auto_subscribe):
        connected.append(auto_subscribe)

    job = SimpleNamespace(id="AJ_1", metadata=json.dumps({"discussion": number}), room=SimpleNamespace(name=club_room(LINK)))
    context = SimpleNamespace(
        job=job, room=room, connect=connect, add_shutdown_callback=callbacks.append, init_recording=lambda options: None,
        shutdown=lambda reason="": gone.append(reason),
    )
    return SimpleNamespace(
        context=context, db=db, room=room, sarvam=sarvam, callbacks=callbacks, gone=gone, connected=connected, number=number,
        discussion=discussion,
    )


async def end(called):
    for callback in called.callbacks:
        await callback()


async def test_one_discussion_from_the_dispatch_to_the_end_in_the_store(called, made_up, tmp_path, caplog):  # noqa: F811
    caplog.set_level(logging.DEBUG)
    room, number = called.room, called.number
    (first, anna), (second, bina) = microphone_of(ANNA, number, "TR_1"), microphone_of(BINA, number, "TR_2")
    room.remote_participants = {one.identity: one for one in (anna, bina)}
    await visit.visit(called.context)
    assert called.connected == ["subscribe_none"] and made_up.open == 0
    room.emit("track_subscribed", SimpleNamespace(sid="TR_1"), first, anna)
    room.emit("track_subscribed", SimpleNamespace(sid="TR_2"), second, bina)
    await until(lambda: room.of("hears") and room.of("hears")[-1]["people"] == [ANNA, BINA])
    assert made_up.open == 2
    room.says(anna, t="ask")
    await asyncio.sleep(0.1)
    room.says(anna, t="done")
    await until(lambda: room.of("spoken") and room.of("spoken")[-1]["q"] is not None)
    assert [message["text"] for message in room.of("says")] == ["He hid it under the mat.", "ಅವನು ಅದನ್ನು ಚಾಪೆಯ ಕೆಳಗೆ ಬಚ್ಚಿಟ್ಟ."]
    assert room.published == ["svaram"] and made_up.texts == ["He hid it under the mat."]
    assert [one.english for one in rows_of(called.db, called.discussion)] == [f"What is the {SECRET}?", "He hid it under the mat."]

    assert called.gone == []
    began = asyncio.get_running_loop().time()
    called.db.execute("UPDATE discussions SET ended_at = 500, why = 'one_left'")
    await until(lambda: called.gone)
    assert asyncio.get_running_loop().time() - began < 1
    await end(called)
    await until(lambda: made_up.open == 0)
    ledger = [json.loads(row) for row in (tmp_path / "ledger.jsonl").read_text().splitlines()]
    settled = {row["request"]: row for row in ledger}.values()
    assert all(row["amount"] != "on its way" for row in settled)
    assert {(row["whose"], row["mark"]) for row in settled} == {(club_room(LINK), None)}, "of everybody's day, and of no single person's"
    assert SECRET not in caplog.text and SECRET not in (tmp_path / "ledger.jsonl").read_text()


@pytest.mark.parametrize("silent_in, checked", [((), True), (("en",), True), (("kn",), False)])
async def test_a_remark_is_checked_but_not_in_a_language_in_which_svaram_speaks_only_when_asked(called, monkeypatch, silent_in, checked):
    ears = []
    monkeypatch.setattr(discussion_visit, "Ear", lambda listening, purse, hearer, terms: ears.append(EarStandIn("kn", hearer)) or ears[-1])
    called.sarvam.english = {"ಅದು ಬಾವಿಯಲ್ಲಿದೆ.": HID}
    microphone, bina = microphone_of(BINA, called.number, "TR_1")
    called.room.remote_participants = {bina.identity: bina}
    monkeypatch.setenv("WORKER_LIMITS", json.dumps(asdict(Limits(only_when_asked_in=",".join(silent_in)))))
    await visit.visit(called.context)
    called.room.emit("track_subscribed", SimpleNamespace(sid="TR_1"), microphone, bina)
    await until(lambda: ears)
    ears[0].hearer.speech_began()
    ears[0].hearer.words("ಅದು ಬಾವಿಯಲ್ಲಿದೆ.")
    ears[0].hearer.speech_ended(quiet_for=5.0)
    await until(lambda: rows_of(called.db, called.discussion))
    await asyncio.sleep(0.05)
    assert [one.english for one in rows_of(called.db, called.discussion)] == [HID] and bool(called.sarvam.asked("read")) is checked
    assert {message["discussion"] for message in called.room.told} == {called.number}
    await end(called)


@pytest.mark.parametrize(("option", "sent"), [({}, True), ({"put_across": "kn-en"}, True), ({"put_across": "en-kn"}, False), ({"put_across": ""}, False), ({"rupees_a_club": 1.9}, False), ({"rupees_a_day": 11.9}, False)])
async def test_what_is_said_aloud_goes_to_the_page_of_whoever_reads_another_language_and_never_to_the_room(called, monkeypatch, option, sent):
    ears, sent_to = [], []
    monkeypatch.setattr(discussion_visit, "Ear", lambda listening, purse, hearer, terms: ears.append(EarStandIn("kn", hearer)) or ears[-1])
    monkeypatch.setenv("WORKER_LIMITS", json.dumps(asdict(Limits(**option))))

    async def publish_data(payload, *, destination_identities, **how):
        sent_to.append((json.loads(payload), destination_identities))

    called.room.local_participant.publish_data = publish_data
    (first, anna), (second, bina) = microphone_of(ANNA, called.number, "TR_1"), microphone_of(BINA, called.number, "TR_2")
    called.room.remote_participants = {one.identity: one for one in (anna, bina)}
    await visit.visit(called.context)
    called.room.emit("track_subscribed", SimpleNamespace(sid="TR_2"), second, bina)
    await until(lambda: ears)
    ears[0].hearer.speech_began()
    ears[0].hearer.words("ಹೌದು")
    ears[0].hearer.speech_ended(quiet_for=1.0)
    await until(lambda: rows_of(called.db, called.discussion))
    await asyncio.sleep(0.4)
    line = {"t": "put_across", "discussion": called.number, "person": BINA, "language": "kn", "text": "She put it into English.", "said": "ಹೌದು"}
    assert [(message, to) for message, to in sent_to if message["t"] == "put_across"] == ([(line, [f"p-{ANNA}"])] if sent else [])
    await end(called)


async def test_when_only_the_rupees_for_typing_are_left_nobody_is_heard(called, made_up, tmp_path, monkeypatch):  # noqa: F811
    monkeypatch.setenv("WORKER_LIMITS", json.dumps(asdict(Limits(rupees_a_day=10, rupees_for_typing=10))))
    microphone, anna = microphone_of(ANNA, called.number, "TR_1")
    called.room.remote_participants = {anna.identity: anna}
    await visit.visit(called.context)
    called.room.emit("track_subscribed", SimpleNamespace(sid="TR_1"), microphone, anna)
    await until(lambda: called.room.of("cannot"))  # and the page says that Svaram cannot help today
    assert made_up.open == 0 and not (tmp_path / "ledger.jsonl").exists()
    await end(called)


async def test_a_store_that_does_not_answer_once_ends_nothing(called, monkeypatch):
    looks, look = [], discussion_visit.Record.is_open

    def is_open(record):
        looks.append(1)
        if len(looks) == 2:
            raise sqlite3.OperationalError("database is locked")
        return look(record)

    monkeypatch.setattr(discussion_visit, "LOOK_EVERY", 0.01)
    monkeypatch.setattr(discussion_visit.Record, "is_open", is_open)
    await visit.visit(called.context)
    await until(lambda: len(looks) > 5)
    assert called.gone == []
    called.db.execute("UPDATE discussions SET ended_at = 500, why = 'quiet'")
    await until(lambda: called.gone)
    await end(called)


async def test_a_second_worker_in_the_club_goes_again(called):
    first = SimpleNamespace(identity="agent-1", kind=rtc.ParticipantKind.PARTICIPANT_KIND_AGENT, track_publications={})
    asked_for = []
    _, anna = microphone_of(ANNA, called.number, "TR_1", asked_for)
    called.room.remote_participants = {"agent-1": first, anna.identity: anna}
    await visit.visit(called.context)
    assert len(called.gone) == 1 and asked_for == []
    await end(called)


@pytest.mark.parametrize("wrong", ["another room", "another club's", "ended", "unknown"])
async def test_a_dispatch_to_the_wrong_room_or_for_no_open_discussion_ends(called, wrong):
    if wrong == "another room":
        called.context.job.room.name = own_room(LINK, ANNA)
    elif wrong == "another club's":
        called.context.job.room.name = club_room("another link")
    elif wrong == "ended":
        called.db.execute("UPDATE discussions SET ended_at = 500, why = 'quiet'")
    else:
        called.context.job.metadata = '{"discussion": 5}'
    await visit.visit(called.context)
    assert len(called.gone) == 1 and called.connected == []


@pytest.mark.parametrize("metadata", ['{"discussion": "5"}', '{"discussion": true}', '{"discussion": null}'])
async def test_a_dispatch_that_names_no_discussion_ends(called, metadata):
    called.context.job.metadata = metadata
    await visit.visit(called.context)
    assert len(called.gone) == 1 and called.connected == []
