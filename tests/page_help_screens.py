"""Every screen of the app with the way to the help on it: the screens of all the other files of screens, brought by those files themselves, on servers that were told where the help is."""

import importlib
from contextlib import contextmanager

from tests import page_alone_browser as kit
from tests.page_alone_server import AloneServer
from tests.page_browser import opener
from tests.page_clubs_screens import ClubsServer, OnTheShelf
from tests.page_evening_screens import EveningServer
from tests.page_evening_screens import Phones as EveningPhones
from tests.page_talk_screens import Phones as TalkPhones
from tests.page_talk_screens import TalkServer
from tests.page_together_browser import TogetherServer

HELP = "https://help.example/reader/"

# {file: {screen: the part of the help it leads to, or None where no way may stand}}. A talk that is on, the count before the book, an open microphone and a question that is being thought about have none. The microphone of the shelf closes at the press
LANDS = {
    "alone": {
        "first_screen": "start", "too_many_new_people": "start", "next_day": "lost", "listening": "listen", "held_back": "listen", "no_connection": "listen", "stopped": "listen",
        "reading_myself": "read", "reading_ahead": "read", "typing": "ask", "typed_while_listening": "ask", "no_microphone": "microphone", "asked_on_the_page": "ask", "the_books_line_alone": "ask",
        "talking_is_over": "trouble", "talking_does_not_work": "trouble", "no_more_questions": "trouble", "the_end": "milestone", "the_end_of_the_text": "read",
        "about_to_ask": "ask", "held_too_short": "ask", "not_heard": "ask", "asking_aloud": None, "asking_aloud_before_a_word": None, "phone_asks": None, "thinking": None, "no_answer_yet": None, "answered_aloud": "ask",
    },
    "back": {"finished_two": "milestone", "two_waits": "milestone", "in_a_club": "milestone", "two_in_mid_night": "lost", "two_on_this_phone": "milestone"},
    "goes_on": {"end_by_ear": "milestone", "end_by_ear_of_two_of_the_first": "milestone", "end_by_eye": "read", "home_after_two_of_the_first": "milestone"},
    "not_yet": {"further_on_by_ear": "ask", "further_on_by_eye": "ask"},
    "nights": {"begun": "listen", "read_by_herself": "read", "where_were_we": "lost", "the_milestones": "lost"},
    "cards": {"none_yet": "cards", "tonight": "cards", "tonight_the_other_side": "cards", "all_done": "cards", "two_came_back": "cards", "no_connection": "cards", "the_quiet_seconds": "cards"},
    "kept": {"change_it": "cards", "no_connection": "cards"},
    "shelf": {"the_shelf": "shelf", "a_short_sheet": "shelf", "nothing_suits": "shelf", "found_three": "shelf", "did_not_come": "shelf", "mic_refused": "shelf", "used_up": "shelf", "looking": "shelf", "she_speaks": "shelf", "the_phone_asks": "shelf"},
    "second": {"its_lines_do_not_come": "trouble", "its_end": "milestone", "stopped": "listen"},
    "together": {
        "door": "invited", "door_with_a_name": "invited", "no_such_club": "invited", "club_is_full": "invited", "door_of_the_inviter": "club", "here_alone": "alone",
        "book_two": "listen", "book_long_names_and_guests": "listen", "stopped_with_friends": "listen", "asking_no_microphone": "microphone", "the_end_with_friends": "milestone",
        "here_four": None, "here_four_who_talk": None, "counting_alone": None, "counting_two": None, "door_typing": None, "asking_does_not_work": "trouble", "answered": None, "asking": None, "thinking": None, "here_no_microphone": None,
    },
    "club": {"together": "club", "alone_in_it": "club", "no_day_who_started_it": "club", "meera_cannot_get_in": "club", "apart_alone": "alone", "apart_talk": None, "apart_talk_no_svaram": None},
    "club_nights": {"reads_night_two": "club", "alone_in_the_room_may_begin": "alone", "she_writes_after_two": "letters", "they_wait_for_her_words": "letters"},
    "together_night": {"book_in_two": "listen", "the_end_of_two": "milestone", "next_alone": "alone", "waits_two": None, "next_counting_two": None},
    "letters": {"nobody_has_written": "letters", "closed": "letters", "three_letters": "letters", "waits_for_her_language": "letters", "does_she_take_it_back": "letters"},
    "writing": {"write_nothing_yet": "letters", "write_a_long_one": "letters", "write_all_for_today": "letters"},
    "leaving": {"leave": "club"},
    "starting": {"start_how": "club", "start_one": "club", "start_letter": "club", "door_who_are_you": "invited", "door_eleven_names": "invited", "door_in_another_club": "invited"},
    "open_club": {"door_of_ours": "invited", "door_is_shut": "invited", "page_of_ours": "letters", "page_of_who_meet": "club", "nobody_new": "club", "take_out": "club"},
    "clubs": {"the_clubs": "club", "nothing_suits": "club", "the_sheet_of_ours": "club", "enough_for_today": "club", "not_here_any_more": "club", "mic_refused": "club", "she_speaks": None, "the_phone_asks": None},
    "evening": {
        "nobody_to_read_with": "evening", "over_for_today": "evening", "the_book_reads": "evening", "stopped": "evening", "the_end": "evening",
        "the_count": None, "the_talk_begins": None, "turn_1": None, "now_you": None, "the_phone_says_no": None, "she_types": None, "the_calls_are_used_up": None,
    },
    "talk": {"over_nobody_came": "alone", "two": None, "five": None, "fact": None, "asking": None, "no_svaram": None, "no_microphone": None, "invited": "listen"},
}  # fmt: skip


def of(file):
    return importlib.import_module(f"tests.page_{file}_screens")


BY_PATH, BY_LINK, BY_VISIT = ("starting", "open_club"), ("together", "together_night", "club", "club_nights", "letters", "leaving", "writing"), ("evening", "talk", "clubs")


@contextmanager
def shown(browser, folder, file, name, code, help_site=HELP, **phone):
    """The page with this screen, as its own file brings it."""
    module, opened = of(file), []
    if file in BY_PATH:
        server = module.server_for(name)(folder)
    elif file in BY_LINK:
        server = getattr(module, {"letters": "LettersServer", "club_nights": "LettersServer", "writing": "WritingServer"}.get(file, "TogetherServer"), TogetherServer)(folder)
    elif file in BY_VISIT:
        server = {"evening": EveningServer, "talk": TalkServer, "clubs": ClubsServer}[file](folder)
    else:
        server = AloneServer(folder)
    server.help_site = help_site
    phones = {"evening": EveningPhones, "talk": TalkPhones, "clubs": OnTheShelf}.get(file, kit.Phones)(browser, server)
    try:
        if file in BY_PATH:
            page = module.bring(name, server, code, opener(browser, server, opened, path=module.path_of(name)), **phone)
        elif file == "writing":
            page = module.bring(name, server, code, opener(browser, server, opened), **phone)
        elif file in BY_LINK:
            page = of("together").bring(name, server, code, opener(browser, server, opened), module.SCREENS, **phone)
        elif file in BY_VISIT:
            page = module.bring(name, server, phones.open, code, **phone)
        elif file in ("cards", "shelf"):
            page = of("alone").bring(name, server, code, phones.open, module.SCREENS, **phone)
        else:
            page = module.bring(name, server, code, phones.open, **phone)
        yield page
        assert phones.problems() + [problem for context in opened for one in context.pages for problem in one.problems] == []
    finally:
        for context in opened:
            context.close()
        phones.close()
        server.stop()
