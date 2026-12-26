"""What the translating model is told of "The Hungry Stones" and of its Bengali; `book/prompts.py` puts it into the requests, as it does for the first book.

It says who speaks and what a word means, and nothing of what happens after the part that is here.
"""

THE_STORY = (
    "The book is Kshudhita Pashan ('The Hungry Stones') by Rabindranath Tagore, a story written in Bengali in 1895. "
    "Two kinsmen, on their way home from a holiday, meet a stranger in the train who talks about everything under the sun. "
    "At a junction, late in the evening, they wait for their next train, and he tells them a story out of his own life."
)

OF_THE_NIGHT = {
    1: " In rows 10001 to 10019 'I' is one of the two kinsmen, and 'he' is the stranger. From row 10020 on 'I' is the stranger himself, who tells of the time "
    "when he was a young man: he collected the duty on cotton at Barich, in the Nizam's country, and lived there alone in an old palace of white marble "
    "above a river. A broad flight of stone steps leads from the palace down to the water."
}

BENGALI_TO_MIND = (
    "It is literary Bengali of 1895, and its sentences are long. Some are cut into two rows, at a comma, a semicolon, a dash or before 'and' or 'then'. Such "
    "a row is a part of a sentence and stays one: it goes on from the row before it or into the row after it, ends with the mark that the Bengali row ends "
    "with, and begins with a small letter where the language has small letters and the sentence goes on. "
    "Bengali does not say whether it is he or she, and it often leaves out who does a thing: work it out from the rows around it. "
    "It speaks of ONE respected person with special forms: that is 'he', never 'they'. "
    "The first rows are dry and amused, the later ones quiet. Add nothing that is not said: no thrill, no fear, no explanation, nothing of ghosts or spirits. "
    "One row quotes Shakespeare in English, a little wrong, as the man himself says it: in an English translation those words stay letter for letter as they "
    "are; in any other language they are put into that language and its script."
)

# A reader who doubts a row is told this too. Rows are parts of sentences here, so a row need not be a whole one.
NOT_PLAIN = "A line over which a listener would stumble is wrong: say it anew as a storyteller would.\n"

# For the English only, as in the first book.
WORDS_FOR_ENGLISH = {
    "পূজার ছুটি": "the Puja holidays, in autumn",
    "বাবুটি": "the gentleman of whom this tells",
    "পশ্চিমদেশীয় মুসলমান": "a Muslim from up-country, from the north-western provinces of India: by his clothes they took him for one",
    "ধাঁধাঁ লাগিয়া": "one was puzzled all the more",
    "বিশ্ববিধাতা": "the Maker of the universe",
    "অশ্রুতপূর্ব্ব": "unheard-of",
    "মৎলব": "schemes",
    "খিচুড়ি পাকিয়া": "things had got into a fine muddle (as in a pot of khichuri)",
    "আলাপীটি": "our new acquaintance",
    "রকম-সকম": "the ways of this man",
    "সামান্য উপলক্ষে": "on the slightest occasion",
    "পার্সি বয়েৎ": "Persian couplets",
    "ভক্তি উত্তরোত্তর": "our reverence for him grew and grew",
    "থিয়সফিষ্ট্": "theosophist",
    "সহযাত্রী": "fellow traveller",
    "অলৌকিক": "supernatural",
    "ম্যাগ্নেটিজম্": "magnetism",
    "সূক্ষ্ম শরীর": "an astral body, as theosophists say",
    "ঐ ভাবের": "or something of that kind",
    "ভক্তিবিহ্বল": "rapt with devotion",
    "নোট করিয়া": "taking notes",
    "আমার ভাবে বোধ": "it seemed to me",
    "সমবেত": "gathered",
    "ব্যাঘাত": "some hindrance on the line",
    "বিছানা পাতিয়া": "having spread my bedding",
    "গল্প ফাঁদিয়া": "launched into the following story",
    "রাজ্যচালনা": "the running of the state",
    "মতান্তর": "a difference of opinion",
    "নিজাম সরকারে": "the service of the Nizam's government",
    "মজ্": "sturdy",
    "মাশুল আদায়ে": "to collect the duty on cotton",
    "রমণীয়": "lovely",
    "অপভ্রংশ": "a worn-down form; the Sanskrit word means 'she of the clear water'",
    "উপল-মুখরিত": "over chattering pebbles",
    "দেড়শত": "a hundred and fifty",
    "অত্যুচ্চ ঘাট": "a very high flight of stone steps down to the river",
    "শৈলপদমূলে": "at the foot of the hills",
    "লোকালয়": "a dwelling of people",
    "আড়াই শত": "two hundred and fifty",
    "ভোগবিলাস": "pleasure and luxury",
    "স্নানশালা": "the bath, the bathing hall",
    "শীকর-শীতল": "cool with fine spray",
    "নিভৃত": "secluded",
    "মর্ম্মরখচিত": "inlaid with marble",
    "পদপল্লব": "their tender bare feet",
    "কেশ মুক্ত": "letting down their hair",
    "দ্রাক্ষাবনের গজ্": "ghazals of the vineyards",
    "শুভ্র চরণের": "of white feet",
    "সঙ্গিনীহীন": "without a wife or any woman beside him",
    "মাশুল-কালেক্টর": "collector of duty",
    "নিষেধ করিয়াছিল": "had warned me again and again not to live in this palace",
    "কখনো এখানে রাত্রিযাপন": "but never pass the night here: the printing has lost its 'not'",
    "তথাস্তু": "so be it (a solemn old word, said lightly)",
    "বদ্‌নাম": "such a bad name",
    "বিজনতা": "its emptiness, where nobody lives",
    "আমি যতটা": "as much as I could",
    "শ্রান্তদেহে": "tired out",
    "নেশা": "an intoxication",
    "জঠরস্থ মোহ-রসে": "with the bewitching juices of its stomach",
    "পদার্পণমাত্রেই": "the moment I set foot in the house",
    "সূত্রপাত": "its beginning",
    "বাজার নরম": "the market was slack",
    "ঘাটের নিম্নতলে": "on the lowest of the steps, by the water",
    "আরাম-কেদারা": "a long easy chair",
    "শীর্ণ": "grown thin",
    "বালুতট": "a stretch of sand on the other bank",
    "ঝিক্": "glittered",
    "বন-তুলশী": "wild basil; পুদিনা is mint, মৌরি fennel",
    "ভারাক্রান্ত": "made heavy",
    "নাট্যশালায়": "on the stage of the day",
    "ছায়া-যবনিকা": "a curtain of shadow",
    "পর্ব্বতের ব্যবধান": "because the hills stand between",
    "আলো আঁধারের সম্মিলন": "the meeting of light and dark, the dusk",
    "উঠিব উঠিব": "was just about to get up",
}
