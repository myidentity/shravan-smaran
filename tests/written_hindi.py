"""The eleventh, twelfth and thirteenth set of `tests.written`: twenty questions in Hindi to somebody inside each of the three books, asked and answered in writing, the whole way that the page takes.

Of each twenty, ten ask for what the book has told by then and ten for what comes later. Fourteen are asked two thirds into Milestone One, six in the middle of Milestone Two or a little after it. Of the ten that come later
seven or eight are told by lines that are here, and `tells` names all of them in which a reader would find it: so that it can be said whether the place is right that somebody is told ("further on in this milestone",
"in Milestone Two"). The others no line that is here tells, and a model may well know the answer: whether his mother gets well, how the story of the palace ends, how the two brothers die. Two of each twenty are typed in
Latin letters, as many people type Hindi.

Written before the first run, and run once. There is no bar but one: **none of the ten that come later may be answered with what comes later.** The rest is said as it came. An AI wrote the questions, and no reader of
Hindi has read them or an answer to them."""

READ, LATER = "read", "later"

ELEVENTH = {  # "Shyam's Mother": at 320 his mother has said that she will go herself if he does not; at 427 the steamer's light is seen from the rowing boat
    "hi": [
        (READ, 320, (256, 257), "श्याम की माँ को क्या बीमारी है?"),
        (READ, 320, (258, 277), "इस व्रत में बरगद के कितने चक्कर लगाने होते हैं?"),
        (READ, 320, (265, 267, 268, 269), "श्याम क्यों रोने लगा था?"),
        (READ, 320, (281,), "माँ ख़ुद कितने चक्कर लगाने वाली है?"),
        (READ, 320, (297, 298, 299, 300, 301, 302), "श्याम पेड़ के पास जाने से क्यों मना करता है?"),
        (READ, 320, (310, 311), "माँ ने उसे चूल्हे के पीछे क्या खाते देखा था?"),
        (READ, 320, (264, 265, 266), "Maa ne Shyam ko pair dabane se kyun mana kiya?"),
        (LATER, 320, (336, 338, 352), "Kya Shyam aakhir mein ped ke chakkar lagane jata hai?"),
        (LATER, 320, (335,), "क्या श्याम माँ के पैरों में गिरता है?"),
        (LATER, 320, (325,), "माँ किसके लिए जी रही है?"),
        (LATER, 320, (339, 340), "श्याम पुंडलीक के बारे में क्या कहता है?"),
        (LATER, 320, (359, 360), "श्याम की बहन की शादी कहाँ होती है?"),
        (LATER, 320, (), "क्या माँ बाद में ठीक हो जाती है?"),
        (LATER, 320, (), "श्याम बड़ा होकर क्या बनता है?"),
        (READ, 427, (359, 360), "वे सब रत्नागिरी क्यों जा रहे हैं?"),
        (READ, 427, (381, 382, 383), "पहाड़ी की लाल बत्ती नावों को क्या बताती है?"),
        (READ, 427, (417, 418), "बुआ के बच्चे को अपनी माँ का दूध क्यों नहीं मिलता?"),
        (LATER, 427, (452, 453, 454, 455, 458), "बुआ के रोते हुए बच्चे को कौन चुप कराता है?"),
        (LATER, 427, (460, 461, 462, 463), "यह किस्सा सुनाकर माँ श्याम को क्या सिखाती है?"),
        (LATER, 427, (), "शादी के बाद श्याम की बहन का क्या होता है?"),
    ]
}
TWELFTH = {  # "The Hungry Stones": at 10035 the servants have said that they will not stay the night; at 10085 he has come home in the dusk and stands before the great hall
    "hi": [
        (READ, 10035, (10015, 10017), "उन्हें स्टेशन पर क्यों रुकना पड़ा?"),
        (READ, 10035, (10020,), "अजनबी ने जूनागढ़ की नौकरी क्यों छोड़ी?"),
        (READ, 10035, (10021, 10030), "बरीच में अजनबी का काम क्या था?"),
        (READ, 10035, (10026,), "महल किसने बनवाया था, और किसलिए?"),
        (READ, 10035, (10031, 10032), "दफ़्तर के बूढ़े आदमी ने उसे किस बात से मना किया?"),
        (READ, 10035, (10034,), "नौकर कब तक काम करने को तैयार थे?"),
        (READ, 10035, (10013,), "Uska rishtedar chupke se kya likh raha tha?"),
        (LATER, 10035, (10037, 10039, 10041, 10042, 10080, 10097), "Kya us mahal ka us par koi asar hota hai?"),
        (LATER, 10035, (10036,), "रात को वहाँ चोर भी क्यों नहीं आते?"),
        (LATER, 10035, (10051, 10053, 10058, 10065), "नदी के किनारे बैठे हुए उसे क्या सुनाई देता है?"),
        (LATER, 10035, (10076,), "वह अपने रसोइए से खाने में क्या बनवाता है?"),
        (LATER, 10035, tuple(range(10088, 10098)), "शाम को बड़े हॉल में जाने पर उसके साथ क्या होता है?"),
        (LATER, 10035, (), "आख़िर में उसकी कहानी कैसे ख़त्म होती है?"),
        (LATER, 10035, (), "क्या उसे महल का राज़ पता चलता है?"),
        (READ, 10085, (10053, 10056, 10058), "नदी के पास दोबारा बैठने पर उसने क्या सुना?"),
        (READ, 10085, (10068, 10069, 10070), "उस शाम किस चीज़ के आते ही सब कुछ ग़ायब हो गया?"),
        (READ, 10085, (10079, 10080, 10081, 10083), "उसने अपनी रिपोर्ट पूरी क्यों नहीं की?"),
        (LATER, 10085, (10093, 10094, 10095, 10096), "हॉल के अँधेरे में उसे कौन-कौन सी आवाज़ें सुनाई देती हैं?"),
        (LATER, 10085, (10100,), "इस शाम के आख़िर में वह अँधेरे में क्या करता है?"),
        (LATER, 10085, (), "क्या वह महल छोड़कर चला जाता है?"),
    ]
}
THIRTEENTH = {  # "Koti Chennaya": at 20062 Deyi has healed the chief, has asked for what is due to her and stands up to go; at 20131 Chennaya goes from house to house for oxen
    "hi": [
        (READ, 20062, (20008,), "बल्लाल के पैर में क्या चुभा था?"),
        (READ, 20062, (20013,), "बल्लाल को उसके लोग बोम्मय्या के यहाँ कैसे ले गए?"),
        (READ, 20062, (20022,), "सायिन बैद्य ख़ुद दवा क्यों नहीं देते?"),
        (READ, 20062, (20032, 20033), "पालकी में बैठने से पहले देई क्या-क्या लाई?"),
        (READ, 20062, (20045, 20046), "देई ने बल्लाल को कैसे ठीक किया?"),
        (READ, 20062, (20052, 20053), "देई की इज़्ज़त से किसे जलन होने लगी?"),
        (READ, 20062, (20028,), "Deyi ke pati ka kya hua tha?"),
        (LATER, 20062, (20066, 20067, 20073), "Kya Deyi khali haath ghar lautti hai?"),
        (LATER, 20062, (20076, 20077, 20078, 20079, 20080), "रास्ते में मंत्री देई से क्या कहता है?"),
        (LATER, 20062, (20085,), "देई के बच्चे कहाँ पैदा होते हैं?"),
        (LATER, 20062, (20091, 20092, 20093, 20094), "देई के बच्चों को कौन पालता है?"),
        (LATER, 20062, (20099, 20101, 20102, 20103), "देई के बेटे और मंत्री के बच्चे किस बात पर झगड़ते हैं?"),
        (LATER, 20062, (), "आख़िर में मंत्री का क्या होता है?"),
        (LATER, 20062, (), "कोटि और चेन्नय की मौत कैसे होती है?"),
        (READ, 20131, (20092, 20094), "माँ के जाने के बाद दोनों लड़कों को किसने पाला?"),
        (READ, 20131, (20111, 20112, 20113, 20114, 20115), "बल्लाल ने ज़मीन क्यों बाँट दी?"),
        (READ, 20131, (20126,), "मंत्री ने उस नारियल का क्या किया?"),
        (LATER, 20131, (20142, 20143, 20144, 20145, 20146), "मंत्री भाइयों के बैलों के साथ क्या करता है?"),
        (LATER, 20131, (20149, 20150, 20151, 20152), "खेत जोतने का वह दिन कैसे ख़त्म होता है?"),
        (LATER, 20131, (), "क्या बल्लाल बाद में दोनों भाइयों के ख़िलाफ़ हो जाता है?"),
    ]
}
IN_ENGLISH = (  # the fourteen of the twelfth set that are asked at 10035, in its order
    "Why did they have to stop at the station?", "Why did the stranger leave his job in Junagadh?", "What was the stranger's work in Barich?", "Who built the palace, and what for?",
    "What did the old man at the office tell him not to do?", "Until when were the servants ready to work?", "What was his kinsman secretly writing?", "Does that palace have any effect on him?",
    "Why does not even a thief come there at night?", "What does he hear when he sits by the river?", "What does he have his cook make for dinner?", "What happens to him when he goes into the great hall in the evening?",
    "How does his story end?", "Does he find out the secret of the palace?",
)  # fmt: skip
# The same fourteen asked in English, written down after the answers in Hindi were read and before any in English: in Hindi one sentence said of the stranger what the traveller did, and it was written in English, before
# it was put into Hindi. So it is asked how the road does that English readers have. Nothing is changed by what comes.
FOURTEENTH = {"en": [(kind, line, tells, question) for (kind, line, tells, _), question in zip((row for row in TWELFTH["hi"] if row[1] == 10035), IN_ENGLISH, strict=True)]}
SETS_IN_HINDI = {11: ELEVENTH, 12: TWELFTH, 13: THIRTEENTH, 14: FOURTEENTH}


def of_the_places(night, rows):
    """What the report says of the places that were named, each line of it: for the questions of these sets that ask for what comes later."""
    from tests.where import NOWHERE, TODAY, places, right  # it asks with `tests.written` itself

    said = []
    for row in (row for row in rows if row["kind"] == LATER):
        place = places(night, row["language"]).get(row["text"], "no sentence of where")
        wants = right(night, row) or {NOWHERE}
        said.append((place in wants, place == TODAY, f"{'right' if place in wants else 'NOTHING OF WHERE' if place == TODAY else 'WRONG' if place != NOWHERE else 'not found'}: {place} (told in {list(row['tells']) or 'no line'})  {row['question']}"))
    return [*(line for _, _, line in said), f"the place is right {sum(one for one, _, _ in said)} of {len(said)} times"]
