"""The first book in Hindi: what the model is told for it alone, and its text, its cuts and its sound in both milestones."""

from book import prompts
from book.books import BOOKS
from book.checks import fault_in
from book.names import load_names, names_for
from book.night import lines_in

MARATHI = lines_in("mr") | lines_in("mr", night=2)


def told(language, book=BOOKS["shyamchi_aai"]):
    given = ([355], [], "355\tx")
    return [prompts.translate_task(language, *given, True, 2, book), prompts.second_read_task(language, *given[1:], False, 2, book)]


def test_who_says_tu_and_of_whom_respect_is_told_for_hindi_alone():
    """Hindi must choose where Marathi and English need not: left to itself the model had his mother say तू and तुम to him by turns, and him speak of her in two ways."""
    hint = prompts.TOLD["shyamchi_aai"].in_language["hi"]
    assert all(hint in task for task in told("hi")) and not any(hint in task for code in ("en", "kn", "te") for task in told(code))
    assert not any(hint in task for task in told("hi", BOOKS["hungry_stones"]))


def fault(number, line):
    return fault_in(number, line, "hi", MARATHI, names_for("hi"))


def test_hindi_has_one_word_for_what_stands_in_many_lines():
    """In Hindi पड़ाव, which is the Marathi's word for the rowing boat, is what the app calls a milestone."""
    assert "नाव" in fault(435, "पड़ाव में भी भीड़ थी।") and fault(435, "नाव में भी भीड़ थी।") is None
    assert "जहाज़" in fault(427, "नाव दूर दिखने लगी थी।") and fault(427, "जहाज़ दूर दिखने लगा था।") is None
    assert "बुआ" in fault(454, "माँ ने प्यार से मौसी के बच्चे को लिया।") and fault(454, "माँ ने प्यार से बुआ के बच्चे को लिया।") is None
    assert "ननद" in fault(456, "माँ पहले दीदी के बच्चे को चुप कराती थीं।") and "दीदी" in fault(452, "माँ ने बुआ से कहा, 'ननद, उसे मुझे दो।'")
    assert "परिक्रमा" in fault(280 + 1, "मैं तीन प्रदक्षिणा लगाऊँगी।") and "बरगद" in fault(298, "मैं वट के पेड़ पर नहीं जाऊँगा।")
    assert fault(407, "किसी का जी मिचलाता है।") is None, "in line 407 the same letters mean that somebody is seasick"
    assert not {"बुआ", "नाव", "जहाज़", "दीदी"} & {name.spelled["hi"] for name in load_names()}, "everyday words are no names"
