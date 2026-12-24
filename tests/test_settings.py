"""The names the server and the worker agree on."""

import pytest

from book.sarvam import Plain
from server.settings import agent_name, club_room, livekit, own_room


def test_two_stores_never_meet_in_one_room():
    """Both have a club 1 with a person 2: only the links differ."""
    assert club_room("one-link") != club_room("another-link")
    assert own_room("one-link", 2) != own_room("another-link", 2) != own_room("another-link", 3)


def test_a_rooms_name_begins_with_the_apps_word_and_does_not_give_the_link_away():
    for name in (club_room("one-link"), own_room("one-link", 2)):
        assert name.startswith("entry-") and "one-link" not in name


@pytest.mark.parametrize("env", [{}, {"AGENT_NAME": ""}, {"AGENT_NAME": " "}, {"AGENT_NAME": "svaram"}, {"AGENT_NAME": "entry-"}])
def test_without_a_name_of_this_app_the_worker_has_no_name(env):
    with pytest.raises(Plain, match="AGENT_NAME"):
        agent_name(env)


def test_livekit_needs_all_three():
    with pytest.raises(Plain, match="LIVEKIT_URL"):
        livekit({"LIVEKIT_URL": "wss://x", "LIVEKIT_API_KEY": "k"})
