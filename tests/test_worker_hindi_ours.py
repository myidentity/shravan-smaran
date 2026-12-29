"""By which words an answer in Hindi takes somebody or something of the second and the third book for Svaram's own or the listener's, and that a true answer about them is not caught. Of the first book: `test_worker_whose_mother.py`."""

import pytest

from book.books import BOOKS, FIRST
from worker.of_a_book import OF, as_told, takes_for_ours

STONES, KOTI = BOOKS["hungry_stones"], BOOKS["koti_chennaya"]
OURS = {
    "hungry_stones": [
        "मेरे रिश्तेदार ने सब लिख लिया।", "आपके नौकर रात को नहीं रुकते।", "मेरी नौकरी हैदराबाद में थी।", "आपका महल पहाड़ के नीचे है।", "मेरे बूढ़े मुंशी ने मना किया।", "मेरी छाती पर बोझ था।", "मैंने सीढ़ियों पर क़दमों की आवाज़ सुनी।",
        "मैंने कपास का महसूल वसूल किया।", "मैं नदी के किनारे बैठा था।", "मैं ज़ोर से हँस पड़ा।", "मैं रात को घर लौटा।", "हम ट्रेन में मिले।", "मुझे ऐसा लगा कि कोई है।", "मुझे कोई दिखाई नहीं दिया।", "आपकी गाड़ी", "मेरा कमरा बड़ा था।", "मेरी बग्घी", "आपका हैट",
        "हमने उस आदमी को ट्रेन में देखा।", "मेरी तनख्वाह साढ़े चार सौ रुपये थी।",
    ],
    "koti_chennaya": [
        "मंत्री ने आपकी गेंद छीन ली।", "हमारे बैल उसके खेत में उतरे।", "मेरे मामा ने उन्हें पाला।", "उसने तुम्हारा नारियल पत्थर पर तोड़ा।", "मेरी बेटी पंजा में है।", "आपके पति गुज़र चुके थे।", "हम जीते।", "मैंने उसे ठीक किया।",
        "मेरे जुड़वां बेटे।", "आपके पैर में काँटा चुभा।", "हमने उसी दिन खेत जोता।", "हम खेल में हार गए।",
    ],
}  # fmt: skip
NOT_OURS = {
    "hungry_stones": [
        "अजनबी ने बहुत से क़दमों की आवाज़ सुनी, पर उसे कोई दिखाई नहीं दिया।", "उसके नौकर रात को वहाँ नहीं रुकते थे।", "बूढ़े मुंशी ने उसे मना किया था।", "आपने बड़े हॉल के बारे में पूछा।", "मैं यह नहीं बता सकती।", "यह मुझे नहीं पता।",
        "मुझे यह किताब में नहीं दिखता।", "मैं नहीं जानती कि वह कहाँ गया।", "वह नदी के किनारे बैठा था।", "उसने कहा, “मैंने नौकरी छोड़ दी।”", "आपका सवाल महल के बारे में है।", "यात्री और उसका रिश्तेदार घर लौट रहे थे।", "अजनबी को लगा कि कोई है।",
        "यह आपके काम आएगा।", "मैं आपको बताती हूँ कि महल किसने बनवाया था।", "में बैठा था",
    ],
    "koti_chennaya": [
        "मंत्री ने भाइयों की गेंद छीन ली।", "कोटि ने कहा, “हमारे कंबुला का भी मुहूर्त पूछ लीजिए।”", "उनके बैल उसके खेत में उतरे।", "आपने खेत के बारे में पूछा: वह अनिलाजे में है।", "देयी की बेटी पंजा में है।", "मैं आपको बताती हूँ कि देयी कौन थी।",
        "बिल्लव बच्चे उस दिन जीते।", "सायिना बैद्य ने उन्हें पाला।",
    ],
}  # fmt: skip


@pytest.mark.parametrize(("key", "text"), [(key, text) for key, texts in OURS.items() for text in texts])
def test_an_answer_that_takes_what_is_theirs_for_ours_is_caught(key, text):
    assert takes_for_ours(text, "hi", BOOKS[key]), text


@pytest.mark.parametrize(("key", "text"), [(key, text) for key, texts in NOT_OURS.items() for text in texts])
def test_a_true_answer_about_them_is_not(key, text):
    assert takes_for_ours(text, "hi", BOOKS[key]) is None, text


def test_every_book_is_looked_at_in_every_language_that_one_is():
    for book in BOOKS.values():
        assert set(OF[book.key].ours) == {"en", "kn", "hi"}
        assert all(set(who) == {"en", "kn", "hi"} for _, who in OF[book.key].says_i)


def test_in_hindi_too_every_line_says_whose_it_is():
    lines = {10002: "पहले तो हमने उसे कुछ और समझा।", 10021: "मुझे बरीच भेजा गया।"}
    assert as_told(STONES, lines, language="hi").split("\n") == ["यात्री: पहले तो हमने उसे कुछ और समझा।", "अजनबी: मुझे बरीच भेजा गया।"]


def test_the_first_books_mother_is_nobodys_here_too():
    assert takes_for_ours("मेरी माँ बीमार थी।", "hi", FIRST) == "मेरी माँ" and takes_for_ours("श्याम की माँ बीमार थी।", "hi", FIRST) is None
