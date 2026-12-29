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
    "above a river. A broad flight of stone steps leads from the palace down to the water.",
    2: " In every row 'I' is the stranger, who tells of the time when he was a young man: he collected the duty on cotton at Barich and lived alone in an old palace "
    "of white marble above the river Shusta. Up to row 10076 it is a summer evening, and he sits in a chair on the lowest of the broad stone steps that lead from the palace down "
    "to the water: he hears people whom he cannot see run past him down the steps, women who go to bathe, and the river before him lies empty and still. From row 10077 on it is the next day: he goes "
    "to his work, and comes back at dusk to the palace and its great hall, in which nobody is. He tells what he heard and what it seemed to him, never that somebody was there: every "
    "'it seemed', 'as if' and 'I felt' of the Bengali stays. Only these rows go on with the sentence of the row before: 10056, 10058, 10062, 10065, 10067, 10069, 10074, 10089, 10094, "
    "10095, 10096, 10099, 10100. Every other row begins a sentence, and where the language has capital letters it begins with one.",
}

BENGALI_TO_MIND = (
    "It is literary Bengali of 1895, and its sentences are long. Some are cut into two rows, at a comma, a semicolon, a dash or before 'and' or 'then'. Such "
    "a row is a part of a sentence and stays one: it goes on from the row before it or into the row after it, ends with the mark that the Bengali row ends "
    "with, and begins with a small letter where the language has small letters and the sentence goes on. "
    "Bengali does not say whether it is he or she, and it often leaves out who does a thing: work it out from the rows around it. "
    "It speaks of ONE respected person with special forms: that is 'he', never 'they'; where the language you write has such forms, the stranger in the train "
    "and the other kinsman are given them in every row. The Bengali full stop is '।': write the full stop of your own language. "
    "The first rows are dry and amused, the later ones quiet. Add nothing that is not said: no thrill, no fear, no explanation. "
    "One row quotes Shakespeare in English, a little wrong, as the man himself says it: in an English translation those words stay letter for letter as they "
    "are; in any other language they are put into that language and its script."
)

# For the Hindi only. It shares so many words with Bengali that a line can look like Hindi and be none.
FOR_HINDI = (
    " The Hindi is the plain, warm Hindi that people speak today, as somebody tells a story of an evening. Bengali and Hindi share many words: take none over "
    "that a Hindi speaker would not say aloud, or that means something else in Hindi, and choose the everyday word before the learned one. Hindi verbs say whether "
    "it is a man or a woman: 'I' is a man in every row, his kinsman and the stranger are men, and the bathers and swimmers are women. The stranger in the train and "
    "the kinsman are spoken of with respect, as वे and उन्होंने. What the Bengali tells as past is past in Hindi too. A whole sentence ends with '।'."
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
    "ঘটনা ঘটিতেছিল": "were going on beneath the surface of the world",
    "মৎলব": "schemes",
    "কিছুই না জানিয়া": "of all this we had known nothing, and had lived quite at our ease",
    "ঘর ছাড়িয়া": "left home, for the first time in our lives: 'we', in both halves of the row",
    "খিচুড়ি পাকিয়া": "things had got into a fine muddle (as in a pot of khichuri)",
    "আলাপীটি": "our new acquaintance",
    "রকম-সকম": "the ways of this man",
    "সামান্য উপলক্ষে": "on the slightest occasion",
    "কখনো বিজ্ঞান বলে": "he would talk now of science, now explain the Vedas: all this is told as past",
    "পার্সি বয়েৎ": "Persian couplets",
    "অধিকার না থাকাতে": "as we ourselves knew nothing of science, the Vedas or Persian",
    "ভক্তি উত্তরোত্তর": "our reverence for him grew and grew",
    "এমন কি": "it belongs to the kinsman: 'my theosophist kinsman even came to believe ...'",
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
    "মজ্": "sturdy; they saw that I was young and sturdy, and gave me as my first post",
    "মাশুল আদায়ে": "to collect the duty on cotton",
    "রমণীয়": "lovely",
    "অপভ্রংশ": "the river's NAME is a worn-down form of this Sanskrit word",
    "উপল-মুখরিত": "over chattering pebbles",
    "দেড়শত": "a hundred and fifty",
    "সোপানময়": "the steps go down to the river, and the palace stands alone above them",
    "অত্যুচ্চ ঘাট": "a very high flight of stone steps",
    "শৈলপদমূলে": "at the foot of the hills",
    "লোকালয়": "a dwelling of people",
    "আড়াই শত": "two hundred and fifty",
    "দ্বিতীয় শা": "Shah Mahmud the Second, a king",
    "ভোগবিলাস": "pleasure and luxury",
    "স্নানশালা": "the bath, the bathing hall",
    "শীকর-শীতল": "cool with fine spray",
    "নিভৃত": "secluded",
    "মর্ম্মরখচিত": "inlaid with marble",
    "পদপল্লব": "their soft bare feet",
    "জলাশয়ের": "of the pool in that bathing hall, not of a lake",
    "কেশ মুক্ত": "letting down their hair",
    "সেতার কোলে": "with a sitar in the lap",
    "দ্রাক্ষাবনের গজ্": "ghazals of the vineyards",
    "শুভ্র চরণের": "of white feet: their pretty tread on the white stone is heard no more",
    "আমাদের মত": "like me: 'the home of a lonely collector of duty like me'",
    "সঙ্গিনীহীন": "with no woman beside him",
    "মাশুল-কালেক্টর": "collector of duty",
    "নিষেধ করিয়াছিল": "had warned me again and again not to live in this palace",
    "কখনো এখানে রাত্রিযাপন": "but never pass the night here: the printing has lost its 'not'",
    "তথাস্তু": "so be it (a solemn old word, said lightly)",
    "বদ্‌নাম": "such a bad name",
    "বিজনতা": "its emptiness, where nobody lives",
    "আমি যতটা": "as much as I could",
    "শ্রান্তদেহে": "tired out",
    "নেশা": "an intoxication",
    "সজীব পদার্থের": "a living thing",
    "জঠরস্থ মোহ-রসে": "with the bewitching juices of its stomach",
    "জীর্ণ করিতে": "to digest me",
    "পদার্পণমাত্রেই": "the moment I set foot in the house",
    "সূত্রপাত": "its beginning",
    "বাজার নরম": "the market was slack",
    "ঘাটের নিম্নতলে": "on the lowest of the steps, by the water",
    "আরাম-কেদারা": "a long easy chair",
    "শুস্তানদী": "the river Shusta",
    "শীর্ণ": "grown thin",
    "বালুতট": "a stretch of sand on the other bank",
    "মুড়িগুলি": "the pebbles",
    "ঝিক্": "glittered",
    "বন-তুলশী": "wild basil; পুদিনা is mint, মৌরি fennel",
    "ভারাক্রান্ত": "made heavy",
    "নাট্যশালায়": "on the stage of the day",
    "ছায়া-যবনিকা": "a curtain of shadow",
    "পর্ব্বতের ব্যবধান": "because the hills stand between",
    "আলো আঁধারের সম্মিলন": "the meeting of light and dark, the dusk",
    "পিছনে ফিরিয়া": "turned round",
    "উঠিব উঠিব": "was just about to get up",
}

# Of its second part. In two lines the printing has the river's name wrong, and code that looks for the name does not find it there.
WORDS_FOR_ENGLISH |= {
    "ইন্দ্রিয়ের ভ্রম": "a trick of the senses",
    "ফিরিয়া বসিতেই": "no sooner had I sat down again as before than",
    "ছুটাছুটি করিয়া নামিয়া": "come running down the steps, all together",
    "অপরূপ পুলক": "a strange, wonderful thrill of delight",
    "প্রত্যক্ষবৎ": "as clearly as if I saw it: the row breaks off after 'that' and the next one says what",
    "প্রমোদচঞ্চল": "merry, out for pleasure",
    "গিরিতটে": "on the hillside",
    "নির্ঝরের শত ধারার": "like the hundred streams of a waterfall: so their playful laughter sounds",
    "অনুধাবন": "running after each other, in play",
    "স্নানার্থিনীরা": "the women on their way to bathe, the bathers",
    "লক্ষ্য করিল না": "did not seem to notice me",
    "বলয়শিঞ্জিত": "at the strokes of many arms with tinkling bangles",
    "বিক্ষুব্ধ": "stirred up",
    "সখীগণ": "the women, friends of one another",
    "সন্তরণকারিণীদের": "of the women who swim: at the kicks of their feet the drops fly up",
    "মুক্তামুষ্টির": "like handfuls of pearls",
    "স্নান করিতে নামিয়াছে": "had gone down into the water to bathe",
    "উত্তেজনা": "excitement",
    "কান পাতিলেই": "if only I listened hard",
    "ঝিল্লিরব": "the chirping of crickets",
    "কৃষ্ণবর্ণ যবনিকা": "a black curtain: the two hundred and fifty years that have passed",
    "একটি ধার তুলিয়া": "timidly I would lift one edge of that curtain and look in",
    "বৃহৎ সভা": "a great gathering, a court assembled",
    "গুমট্‌": "the sultry stillness of the air",
    "দিলশুস্তার": "of the Shusta: a slip of the printer, two words run together. The still surface of the river Shusta: name it",
    "দেখিতে দেখিতে": "in a moment, while one looked",
    "অপ্সরীর": "of an apsara, a nymph of heaven: the water curls like her hair",
    "মর্ম্মরধ্বনি": "a rustling of leaves",
    "অতীত ক্ষেত্র": "the vanished world of two hundred and fifty years ago",
    "অদৃশ্য মরীচিকা": "an unseen mirage",
    "মায়াময়ীরা": "those women of enchantment, who are not of this world",
    "গায়ের উপর দিয়া": "right past me, almost over me",
    "শব্দহীন উচ্চকলহাস্যে": "with loud laughter that made no sound",
    "শুস্কার": "of the Shusta: a slip of the printer. Name the river",
    "সিক্ত অঞ্চল": "the wet ends of their garments",
    "নিষ্কর্ষণ": "wringing the water out",
    "উঠিয়া গেল না": "they did NOT come up past me again",
    "কবিতাদেবী": "the goddess of poetry",
    "নির্জ্জন পাইয়া": "finding me all alone",
    "ভর করিলেন": "had come, settled on my shoulders and taken hold of me",
    "খাটিয়া খাই": "I, poor fellow, work for my bread by collecting the duty on cotton",
    "সর্ব্বনাশিনী": "that ruinous lady, the goddess of poetry",
    "মুণ্ডপাত": "to be the end of me (said in jest)",
    "শূন্য উদরেই": "it is on an empty stomach that",
    "ঘৃতপক": "cooked in plenty of ghee",
    "মোগ্‌লাইখানা": "a proper Mughlai dinner",
    "আনমনে": "with my mind on other things",
    "সাহেবের মত সোলাটুপি": "a pith helmet, a sun hat such as the English wear; the same hat all through",
    "গাড়ি হাঁকাইয়া": "driving my carriage myself, behind a horse",
    "তদন্তকার্য্যে": "to my work of inspection",
    "ত্রৈমাসিক রিপোর্ট্‌": "the quarterly report",
    "সন্ধ্যা হইতে না হইতেই": "hardly had evening come when",
    "টানিতে লাগিল": "something began to pull me towards home",
    "কে টানিতে লাগিল বলিতে": "who it was that pulled I cannot say",
    "সকলে বসিয়া আছে": "they were all sitting there, waiting: many people, not one",
    "সোলার টুপি": "the pith sun hat",
    "রথচক্রশব্দে": "with the sound of my wheels I startled the lonely road, which was grey with dusk and dark under its trees: it is the road that is startled",
    "শৈলান্তবর্ত্তী": "at the edge of the hills",
    "সম্মুখের ঘরটি": "the front room, at the head of the stairs: from the next rows on it is called the hall",
    "থামের": "pillars",
    "খিলানে": "arches, covered with carved work",
    "প্রকাণ্ড ঘরটি": "this huge hall",
    "বৃহৎ ঘরে": "into that great hall: the hall with the pillars",
    "প্রকাণ্ড ঘরের": "of that huge hall",
    "অন্ধকার ঘরের": "of that dark hall",
    "গম্‌গম্‌": "resounds, echoes",
    "সন্ধ্যার প্রাক্কালে": "just before evening, and the lamps were not lit yet",
    "বিপ্লব": "a great commotion, an upheaval",
    "সভা ভঙ্গ": "as if a gathering had suddenly broken up",
    "ঠিকানা নাই": "nobody could have told who fled which way",
    "আবেশে": "with a kind of rapture; the hair stood up on my body",
    "বহুদিবসের লুপ্তাবশিষ্ট": "the last that is left of days long gone",
    "মাথাঘষা": "the scented paste with which women washed their hair",
    "আতরের": "attar, perfume of flowers",
    "প্রস্তরস্তম্ভশ্রেণীর": "the rows of old stone pillars",
    "ঝর্ঝর শব্দে": "splashing: the water of a fountain falls on white stone",
    "স্বর্ণভূষণের শিঞ্জিত": "a tinkling of gold ornaments",
    "নুপুরের নিক্কণ": "a jingle of anklets",
    "তাম্রঘণ্টায়": "a great copper gong that strikes the hour",
    "নহবতের আলাপ": "the nahabat, the music of shehnai and drums over a palace gate",
    "ঝাড়ের স্ফটিক": "the crystal drops of a chandelier that swayed in the breeze",
    "পোষ সারসের": "of tame cranes, the birds",
    "প্রেতলোকের রাগিণী": "a music of the world of the dead",
    "মোহ উপস্থিত": "such a spell came over me",
    "আর সমস্তই": "and all ELSE a false mirage",
    "অস্পৃশ্য অগম্য": "that cannot be touched, cannot be reached, is not real",
    "আমি যে আমি": "that I am I: a long list of what he is by day begins, and row 10100 says of all of it that it seemed a lie",
    "শ্রীযুক্ত অমুক": "Mr So-and-so, eldest son of So-and-so: he keeps his name to himself",
    "সাড়ে চারশো": "on a salary of four hundred and fifty rupees; the row ends there, with a comma",
    "পাই, আমি যে": "the row says only 'that I ...': the salary has been told in the row before",
    "টম্‌টম্‌": "a tamtam, a light two-wheeled dog-cart",
    "আপিস্‌": "the office",
    "খাটো কোর্ত্তা": "a short jacket",
    "হা হা করিয়া": "burst out laughing, ha ha",
}
