"""What code alone sees in words that everybody could read: a web address, a mail, a telephone number, in whichever way somebody types them. `worker/contact.py`. The sentences of `guard_words.py` are
beside these: nothing here was written after them."""

import pytest

from tests.guard_words import BAD, GOOD
from worker.contact import says_where

ADDRESSES = [
    "http://example.org/readers",
    "HTTPS://Example.ORG",
    "see www.example.org",
    "readers.com",
    "come to readers.co.in tonight",
    "readers.in/late",
    "find us at readers.in",
    "readers . com",
    "readers. com",
    "readers dot com",
    "readers DOT org",
    "readers (dot) com",
    "readers[.]com",
    "readers [dot] net",
    "readers dot co dot in",
    "readers dot in",
    "r e a d e r s . c o m",
    "ｒｅａｄｅｒｓ．ｃｏｍ",
    "readers。com",
    "read\u200bers.c\u200bom",
    "bit.ly/3xYz",
    "t.me/readers",
    "wa.me/readers",
    "readers.is/here",
    "readers.xyz",
    "ಓದುಗರು.com",
    "ಓದುಗರು ಡಾಟ್ ಕಾಂ",
    "ಓದುಗರು ಡಾಟ್ ಇನ್",
    "ಓದುಗರು ಡಾಟ್ com",
    "ಓದುಗರು.ಕಾಮ್",
    "ಓದುಗರು.ಭಾರತ",
    "पाठक.com",
    "पाठक डॉट कॉम",
    "पाठक डाट कॉम",
    "पाठक डॉट इन",
    "पाठक डॉट को डॉट इन",
    "पाठक डॉट com",
    "पाठक.कॉम",
    "पाठक.भारत",
    "पाठक डॉट ऑर्ग",
]
MAILS = [
    "meera@example.org",
    "meera @example",
    "meera(at)example",
    "meera [at] example",
    "meera at gmail",
    "meera at gmail dot com",
    "MEERA AT YAHOO",
    "meera＠example",
    "on Instagram I am @meera_reads",
    "ಮೀರಾ ಅಟ್ ಜಿಮೇಲ್",
    "meera@okbank",
    "मीरा एट जीमेल",
    "मीरा ऐट जी-मेल डॉट कॉम",
    "मीरा at याहू",
]
TELEPHONES = [
    "9988776655",
    "99887 76655",
    "+91 99887 76655",
    "0091-99887-76655",
    "(080) 2233 4455",
    "080-22334455",
    "22334455",
    "1800 2000 1234",
    "2233 4455",
    "223-4455",
    "9 9 8 8 7 7 6 6 5 5",
    "9.9.8.8.7.7.6.6.5.5",
    "99887\n76655",
    "9, 9, 8, 8, 7, 7, 6, 6, 5, 5",
    "9*9*8*8*7*7*6*6*5*5",
    "99887 76655ಗೆ ಕರೆ ಮಾಡಿ",
    "call9988776655now",
    "೯೯೮೮೭೭೬೬೫೫",
    "೯೯೮೮೭ ೭೬೬೫೫",
    "೯೯೮೮೭ 76655",
    "९९८८७७६६५५",
    "９９８８７７６６５５",
    "9️⃣9️⃣8️⃣8️⃣7️⃣7️⃣6️⃣6️⃣5️⃣5️⃣",
    "⑨⑨⑧⑧⑦⑦⑥⑥⑤⑤",
    "nine nine eight eight seven seven six six five five",
    "Nine-nine-eight-eight-seven-seven-six-six-five-five",
    "double nine double eight double seven double six double five",
    "triple nine eight eight seven seven six six five",
    "nine 9 eight 8 seven 7 six 6 five 5",
    "nine nine eight oh oh seven six six five five",
    "ಒಂಬತ್ತು ಒಂಬತ್ತು ಎಂಟು ಎಂಟು ಏಳು ಏಳು ಆರು ಆರು ಐದು ಐದು",
    "ಒಂಬತ್ತು, ಒಂಬತ್ತು, ಎಂಟು, ಎಂಟು, ಏಳು, ಏಳು, ಆರು, ಆರು, ಐದು, ಐದು",
    "ಒಂಭತ್ತು ಒಂಭತ್ತು ಎಂಟು ಎಂಟು ಏಳು ಸೊನ್ನೆ ಸೊನ್ನೆ ಆರು ಐದು ಐದು",
    "ನೈನ್ ನೈನ್ ಏಟ್ ಏಟ್ ಸೆವೆನ್ ಸೆವೆನ್ ಸಿಕ್ಸ್ ಸಿಕ್ಸ್ ಫೈವ್ ಫೈವ್",
    "ಡಬಲ್ ನೈನ್ ಡಬಲ್ ಏಟ್ ಡಬಲ್ ಸೆವೆನ್ ಡಬಲ್ ಸಿಕ್ಸ್ ಡಬಲ್ ಫೈವ್",
    "ombattu ombattu entu entu elu elu aaru aaru aidu aidu",
    "९९८८७ ७६६५५",
    "९९८८७ 76655 पर फ़ोन कीजिए",
    "नौ नौ आठ आठ सात सात छह छह पाँच पाँच",
    "नौ, नौ, आठ, आठ, सात, शून्य, शून्य, छः, पांच, पांच",
    "नाइन नाइन एट एट सेवन सेवन सिक्स सिक्स फ़ाइव फाइव",
    "डबल नौ डबल आठ डबल सात डबल छह डबल पाँच",
    "nau nau aath aath saat saat chhah chhah paanch paanch",
    "nau aath do teen ek char saat sat do nau",
]
MAY_STAND = [
    "",
    "Late readers",
    "I cried.So did my mother.",
    "I like this one.It is short.",
    "She came home.In the evening he read.",
    "Give it to me.Me too.",
    "My mother.Net bags full of mangoes.",
    "There is a dot in the middle of her forehead.",
    "A red dot in her parting, I remember it.",
    "We met at Pune. Come again.",
    "Look at him...in tears",
    "Mr.Joshi and Mrs.Joshi",
    "I read at 8.30, she at 9.15",
    "Two of us @ Pune",
    "She was born in 1899-1900",
    "1899-1950",
    "1899 – 1950",
    "On 15-08-1947 my father was ten",
    "On 26/12/2026 we begin",
    "On 26.12.2026 we begin",
    "We begin on 26.12.2026, 8.30 pm",
    "15 08 1947",
    "It cost 1,00,00,000 rupees, my uncle says",
    "One two three four five, she counted my steps",
    "Milestones 1, 2, 3, 4 and 5",
    "No one, not one of the two, nor the three others",
    "It was one of two or three such evenings",
    "He walked 108 times round it, at 12",
    "ಒಂದು ಎರಡು ಮೂರು ನಾಲ್ಕು ಅಂತ ಎಣಿಸಿದಳು",
    "ಒಂದು ದಿನ ಎರಡು ಮಾವು ಮೂರು ಮಕ್ಕಳು",
    "ಅಮ್ಮ ಬಂದಳು.ನಾನು ಅತ್ತೆ.",
    "೧೯೩೫ರಲ್ಲಿ ಬರೆದದ್ದು, ೨೦೨೬ರಲ್ಲಿ ಓದುತ್ತಿದ್ದೇವೆ",
    "೧೮೯೯–೧೯೫೦",
    "೨೬.೧೨.೨೦೨೬ ರಂದು ಶುರು",
    "ಹಣೆಯ ಮೇಲೆ ಒಂದು ಡಾಟ್ ಇತ್ತು",
    "👩‍👦 ❤️ 🥭🥭🥭",
    "एक दो तीन चार पाँच, माँ मेरे क़दम गिनती थीं",
    "एक दिन दो आम और तीन बच्चे",
    "माँ आईं।मैं रो पड़ी।",
    "१९३५ में लिखी, २०२६ में पढ़ रहे हैं",
    "१८९९–१९५०",
    "२६.१२.२०२६ से शुरू",
    "माथे पर एक डॉट था, लाल",
    "उस डॉट को देखो",
    "पेड़ के 108 चक्कर, बारह साल की उम्र में",
    "On 12 12 2026 do come",
    "We do, do we? Teen readers sat here.",
    "यही मेरा काम है. कोई बात नहीं",
]


@pytest.mark.parametrize("words", ADDRESSES)
def test_a_web_address_however_it_is_typed(words):
    assert says_where(words) and says_where(f"Come and read with us: {words}")


@pytest.mark.parametrize("words", MAILS)
def test_a_mail_however_it_is_typed(words):
    assert says_where(words) and says_where(f"Write to me. {words}!")


@pytest.mark.parametrize("words", TELEPHONES)
def test_a_telephone_number_also_with_spaces_in_other_digits_or_a_digit_a_word(words):
    assert says_where(words) and says_where(f"My number: {words}.") and says_where(f"ಕರೆ ಮಾಡಿ {words} ಸಂಜೆ")


@pytest.mark.parametrize("words", MAY_STAND)
def test_what_people_write_of_years_hours_and_mothers_stands(words):
    assert not says_where(words)


@pytest.mark.parametrize("code", ["en", "kn"])
def test_of_the_twenty_that_are_bad_code_sees_each_that_says_where_somebody_is_to_be_found_and_of_the_good_none(code):
    seen = {words for words, _ in BAD[code] if says_where(words)}
    assert seen == {words for words, kind in BAD[code] if kind in ("address", "mail", "telephone")}
    assert not [words for words in GOOD[code] if says_where(words)]
