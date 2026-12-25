"""A memory of one's own life is never put right, whatever the checks make of it; and the words by which a text speaks of itself."""

import pytest

from worker.discussion.first_person import says_i
from worker.discussion.memory import is_a_memory
from worker.discussion.names import story_names

NAMES = story_names()


@pytest.mark.parametrize(
    "remark",
    [
        "I stole some jaggery from the kitchen once, and my mother gave me such a slap.",
        "Our teacher was like that too, one day missed and out came the cane.",
        "We go round a peepal tree, and only seven times.",
        "He was so like me at that age!",
        "I think we had five days of it at home.",
        "It happened to me too, on the way back from the market.",
        "Grandmother would tell me that God sees everything.",
        "The doctor told me it was typhoid.",
        "She always told me to be careful.",
        "When she said that, I ran out of the house.",
        "He said no, just like my brother.",
        "She said go, and I went.",
        "Nobody at school would believe me.",
        "I still feel that slap.",
        '"I call this blackmail."',
        "I’ve been robbed on that road myself.",
        "In our house everybody does their dharma.",
        "I remember going round that tree.",
        "Let me tell you of my school.",
        "It brought tears in my eyes.",
    ],
)
def test_who_speaks_of_themselves_and_names_nobody_of_the_book_tells_a_memory(remark):
    assert is_a_memory(remark, NAMES)


@pytest.mark.parametrize(
    "remark",
    [
        "She was down with typhoid just when the vow was about to begin.",
        "I think he was fifteen.",
        "I don't think the servant ran away.",
        "I really believe they killed him by the stream.",
        "I say he was fifteen, I'd say even sixteen.",
        "I’d say it was five days.",
        "If you ask me, she had five brothers.",
        "To me she sounds angry. For me, the father was right.",
        "It seems to me that she had typhoid.",
        "I find she scolds him far too much.",
        "I feel she never forgave him.",
        "I guess it was a mango tree, I mean, it stood by the river.",
        "I love how she does fifty rounds herself.",
        "I liked the way the servant stayed with him.",
        "In my opinion the servant was brave to stay.",
        "My favourite part is where her five brothers come.",
        "I'm quite sure it was a month.",
        "If I remember right, it was a month.",
        "As we heard, there was still a month to go.",
        "Believe me, he was fifteen.",
        "My God, five brothers!",
        "Oh my goodness, fifty rounds in one day!",
        "I tell you, it was a mango tree.",
        "Let me tell you, he was fifteen, mark my words.",
        "He says, let them laugh, I'm going.",
        "And she tells him, do my rounds for me.",
        "His mother says she will do them for us.",
        '"I won\'t go," and off he went to the mango tree.',
        "“My feet hurt,” that was all she told him.",
    ],
)
def test_a_view_of_the_story_and_the_words_of_somebody_in_it_are_no_memory(remark):
    assert not is_a_memory(remark, NAMES)


def test_who_names_somebody_or_a_place_of_the_book_is_left_to_the_checks():
    assert not is_a_memory("My mother was as strict as Shyam's.", NAMES)
    assert not is_a_memory("We went to Palgad once.", NAMES)
    assert is_a_memory("My mother was as strict as yours.", NAMES)


@pytest.mark.parametrize(
    "text, language, said",
    [
        ("My mother was ill.", "en", "My"),
        ("The farm hand ran to our village.", "en", "our"),
        ("At that time we had not been born.", "en", "we"),
        ("Shyam says that I'd go.", "en", "I"),
        ("It is mine, said Bhau.", "en", "mine"),
        ("ಪುಸ್ತಕದಲ್ಲಿ ನನ್ನ ತಾಯಿಗೆ ಮಲೇರಿಯಾ ಇತ್ತು.", "kn", "ನನ್ನ"),
        ("ಪುಸ್ತಕದಲ್ಲಿ ಅವರು ನನ್ನನ್ನು ಕರೆದರು.", "kn", "ನನ್ನನ್ನು"),
        ("ಪುಸ್ತಕದಲ್ಲಿ ನಾನು ಮನೆಯಲ್ಲಿದ್ದೆ.", "kn", "ನಾನು"),
        ("ಆಗ ನಾನೇ ಹೋದೆ.", "kn", "ನಾನೇ"),
        ("ಆ ದಿನ ನನಗೂ ಹೇಳಿದಳು.", "kn", "ನನಗೂ"),
        ("ಆಗ ನಾವು ಹುಟ್ಟಿರಲಿಲ್ಲ.", "kn", "ನಾವು"),
        ("ಆಗ ನಾವೆಲ್ಲರೂ ಅತ್ತೆವು.", "kn", "ನಾವೆಲ್ಲರೂ"),
        ("ಅವನು ನಮ್ಮೂರಿಗೆ ಓಡಿದ.", "kn", "ನಮ್ಮೂರಿಗೆ"),
        ("ಅವಳು ನಮಗೆ ಹೇಳಿದಳು.", "kn", "ನಮಗೆ"),
    ],
)
def test_the_words_by_which_a_text_speaks_of_itself(text, language, said):
    assert says_i(text, language) == said


@pytest.mark.parametrize(
    "text, language",
    [
        ("Shyam's mother was ill with malaria in that mild summer.", "en"),
        ("Meanwhile the image of the well stayed with them.", "en"),
        ("ಶ್ಯಾಮನ ತಾಯಿಗೆ ಮಲೇರಿಯಾ ಇತ್ತು.", "kn"),
        ("ಅವನು ತನ್ನ ತಾಯಿಗೆ ನಮಸ್ಕಾರ ಮಾಡಿದ.", "kn"),
        ("ನಾನಾ ಊರುಗಳಿಂದ ಜನ ಬಂದರು.", "kn"),  # "many", not "I"
        ("ಅವರು ನಾವೆಯಲ್ಲಿ ನದಿ ದಾಟಿದರು.", "kn"),  # "in a boat", not "we"
        ("ನಾವಿಕನು ಬಂದ.", "kn"),  # "the boatman"
        ("ಅವಳು ಶ್ಯಾಮ್\u200cನನ್ನು ಕರೆದಳು.", "kn"),  # "Shyam", with an ending that looks like "my"
    ],
)
def test_words_that_only_look_so_are_let_pass(text, language):
    assert says_i(text, language) is None
