"""What asking the shelf in Hindi may say of the two books of which no more is told than their row's own sentence (`worker/kept_back.py`)."""

import pytest

from book.shelf import load_shelf
from worker.kept_back import tells_too_much

STAYS = {
    "hungry_stones": ["यह भूतों की कहानी है।", "यह एक पुराने सफ़ेद महल की डरावनी कहानी है।", "एक कर-अधिकारी अकेला उस पुराने सफेद महल में आता है, जिससे सब कतराते हैं।", "रवीन्द्रनाथ ठाकुर की एक छोटी कहानी।", "आपने भूत-प्रेत की कहानी माँगी।", "यह रवींद्रनाथ टैगोर की लिखी बांग्ला कहानी है।"],
    "koti_chennaya": ["एक मुखिया को काँटा चुभता है; उसे बस एक औरत ठीक कर सकती है।", "यह तुलु प्रदेश की पुरानी लोककथा है।", "यह दो भाइयों की पुरानी कहानी है।", "पंजे मंगेश राव की लिखी कन्नड़ किताब।"],
}  # fmt: skip
GIVES_WAY = {
    "hungry_stones": ["यह प्रेम और भूतों की कहानी है।", "महल उसे अपने वश में कर लेता है।", "वह हर रात महल में लौटता है।", "एक पागल आदमी वहाँ चिल्लाता है।", "उसे ईरानी लड़की दिखती है।", "महल में भूत रहते हैं।", "वह अकेला मरता है।"],
    "koti_chennaya": ["दो वीर भाई अंत में मारे जाते हैं।", "यह युद्ध की कहानी है।", "देयी मर जाती है।", "मंत्री उनसे बदला लेता है।", "यह दो वीर भाइयों की कहानी है।"],
}  # fmt: skip


def pairs(texts):
    return [(book, text) for book, some in texts.items() for text in some]


@pytest.mark.parametrize(("book", "why"), pairs(STAYS))
def test_its_kind_its_writer_and_its_own_sentence_stay(book, why):
    assert not tells_too_much(why, book, "hi")


@pytest.mark.parametrize(("book", "why"), pairs(GIVES_WAY))
def test_whatever_says_more_gives_way(book, why):
    assert tells_too_much(why, book, "hi")


def test_the_rows_own_sentence_may_stand():
    for book in load_shelf().books:
        if "hi" in book.says:
            assert not tells_too_much(book.says["hi"], book.id, "hi"), book.id
