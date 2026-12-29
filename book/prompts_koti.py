"""What the translating model is told of "Koti Chennaya" and of its Kannada; `book/prompts.py` puts it into the requests, as it does for the first book.

It says who is who as far as each part goes and what a word means there, and nothing of what happens after the last one that is here.
"""

THE_STORY = (
    "The book is Koti Chennaya by Panje Mangesha Rao, printed in Kannada in 1924: he tells an old story that is sung in the Tulu country, on the west coast of "
    "India. Long ago a chief treads on a thorn, and nobody can heal him, until a woman who knows medicine is brought to his house."
)

OF_THE_NIGHT = {
    1: " Who is who: the Ballala is the chief of Padumale, Perumalu by name; 'Ballala' is what such a chief is called. Bommaya and Ammanna tried to heal him "
    "first. Deyi is the healer, a woman, a widow since a short while and soon to bear a child; people call her Baiditi, which is what a woman of the healers' "
    "families is called, as a man of them is called Baidya. Sayina is her elder brother. Mallaya is the chief's minister; his title is Buddhivanta. Kinnidaru is "
    "Deyi's daughter. In the last rows Deyi's twin boys are born and named: Koti, and Chennaya.",
    2: " By now the woman has healed him, and her twin boys are born and have their names. Who is who: Deyi, whom people call Baiditi, is their mother. Koti is the elder of the "
    "twins, Chennaya the younger; 'Koti and Chennaya' are always the two of them. The Ballala is the chief of Padumale, Perumalu by name. Mallaya is his minister; his "
    "title is Buddhivanta, and he is called by it alone in most rows: always write it as a name, Buddhivanta. Ammanna Baidya is a healer. Sayina Baidya is a distant uncle of "
    "the twins on their mother's side, and Sayina Baiditi the woman of his house. The twins are of the Billavas, whose healers are called Baidyas; the minister is of the "
    "Okkaligas, who farm the land: these are the names of communities and stay as they are. The Kambula is a great wet rice field, and also the day of the year on which "
    "it is ploughed with many oxen, levelled and sown, a feast for the village; a man's Kambula is his own field and his own day. Anilaje and Eraje are places with fields.",
}

KANNADA_TO_MIND = (
    "It is the Kannada of a storyteller of 1924: plain and quick, with short sentences and with pairs of words that sound alike. "
    "What somebody says is often spread over several rows: a row may hold only one cry or one question of it, and the row after it says who spoke. Such a row "
    "stays a row of its own. What is said stays in the speaker's own words and between quotation marks, never 'he said that ...': where the Kannada row has an "
    "opening mark “ or a closing mark ”, your row has it too, at the same words, and no other. "
    "Some long sentences are cut into two rows at a comma or a semicolon: such a row stays a part of a sentence, ends with the mark that the Kannada row ends "
    "with, and begins with a small letter where the sentence goes on. "
    "Kannada often leaves out who does a thing: work it out from the rows around it. Deyi is 'she', the Ballala is 'he'. "
    "“ಎಂದು” after a speech only says that it was said or thought. “ಅವ್ವಾ” is 'mother', said with respect to a woman who is not one's mother. "
    "Where the Kannada says a thing without decoration, so do you: add no word of explanation, no praise and no blame. What the minister shouts is rude, and "
    "stays exactly as rude as it is, no more and no less."
)

# For one language alone: whom one says तू, तुम or आप to is not in the English, and only half in the Kannada.
IN_LANGUAGE = {
    "hi": " The Hindi is that of a village storyteller today: short, everyday words that everybody understands at first hearing, neither learned Sanskrit words nor courtly "
    "Persian ones, no Kannada word but the names, and no English word in Hindi letters. The storyteller speaks of each single person in the singular, as the Kannada does, of the Ballala too: 'बल्लाल ने कहा', "
    "'बल्लाल गिर पड़ा', 'देई उठी'; of the two brothers in the plural. The Ballala says तुम to Deyi, whom he calls mother, to his men and to the two brothers; Deyi "
    "says आप to the Ballala; the brothers say आप to the minister, and he says तुम to them. What Deyi says of herself is said as a woman says it. "
    "A sentence that is over ends with the danda ।, a question with ?, a cry with !; a row that ends with a comma or a semicolon in the Kannada ends with it in Hindi. "
    "The English is there for its sense only: it is stiff in places, and the Hindi follows neither its order of words nor its turns, but says the Kannada as one would say it in Hindi."
}

NOT_PLAIN = "A line over which a listener would stumble is wrong: say it anew as a storyteller would.\n"

# For the English only, as in the first book.
WORDS_FOR_ENGLISH = {
    "ಒಂದೊಂದು ಭಾಗವನ್ನು": "each part of the country had kings of its own, each of another house",
    "ಎಲಾ!": "'Hey!', an impatient cry",
    "ಬಿದ್ದವೊ ಇಲ್ಲವೊ": "hardly had these words left his mouth when ...",
    "ಯಾವುದೊಂದೂ ಇಲ್ಲದೆ": "he had none of these: no taste for food, no sleep in his bed, no cheer in his heart",
    "ಮಡಗಿ": "laid them in the palanquin: the herbs and the coconut",
    "ಬರವನ್ನೇ": "kept looking out for her",
    "ಉಳಿಸಿಕೊಡವ್ವಾ": "save it, mother!",
    "ಎನ್ನಿಸಿಬಿಡವ್ವಾ": "let it be said, mother!",
    "ಹೋಗತಕ್ಕದ್ದೇ": "'By all means, go!'",
    "ಮಾತು ಕೇಳಬೇಕು": "'I must have a word with him'",
    "ಅಬ್ಬ!": "a cry of scorn: 'Ugh!'",
    "ತುಳುರಾಜ್ಯದ": "of the Tulu country",
    "ಬಂಗರು ಮನೆಯವರು": "the house of the Bangas",
    "ಸೀಮೆಗೆ": "of one district",
    "ಪಟೇಲರು": "patels, the heads of villages today",
    "ಗುರಿಕಾರ": "a headman",
    "ನಾಲ್ಕಾರು ಮಂದಿ": "four or six of them",
    "ಅಧಿಕಾರಿ": "an officer over them",
    "ಇವನಿಗೆ ಬಲ್ಲಾಳ ಎಂದು": "he was called a Ballala",
    "ದಕ್ಷಿಣ ಕನ್ನಡ": "the district of South Kanara, as it was called when the book was printed",
    "ತಾಲೂಕಿನ": "of the taluk, a part of a district",
    "ಸಂಗಾತಿಯವರೊಡನೆ": "with his companions",
    "ಕಾಸರ್ಕನ": "of a kasarka, a bitter wild tree: 'a sharp kasarka thorn'",
    "ನರನರನೆ": "the pain shot up to his head",
    "ಎಂಬವ": "'close by, there is one called Budi Bommaya ...': he cannot finish",
    "ಬೂದಿ": "Budi is a part of the man's name, Budi Bommaya: it is not translated",
    "ಕಣ್ಣು ಕತ್ತಲೆ": "it grew dark before his eyes",
    "ಮಲೆಗೆ": "into the hill forest",
    "ಗಳ ಕಡಿದು": "cut poles",
    "ಚಟ್ಟೆಕಟ್ಟಿ": "tied them into a litter",
    "ಚಾವಡಿ": "the hall of a house, open in front, where guests are received",
    "ಮುಳ್ಳು ಕೀಳುವವರು": "those who draw out thorns came and looked: each row half says that they did what they could, and it did not help",
    "ಮಂತ್ರಮಾಡುವವರು": "those who say spells",
    "ಬಲ್ಲಾಯನ": "of the diviner: 'the diviner Bommaya made his offering'",
    "ಉರಿ ನೋವು": "the burning pain, the swelling and the red pus",
    "ಕಡ್ಡಿಯಂತೆ": "as thin as a stick",
    "ಮಾಗಣೆಯ": "of the villages around",
    "ಬೀಡಿಗೆ": "to the beedu, the great house of the chief: 'the chief's house'",
    "ಬೀಡಿನ": "of the chief's house",
    "ಬೀಡಿಗಾಗಿ": "on his way to the chief's house",
    "ಹಿಂದೆರಳು": "went back again, their eyes full of tears",
    "ಚಾಳೀಸು": "the weak sight that comes with age: 'his sight has gone with age'",
    "ಅಂತೆ": "so people say",
    "ತುಂಬಿದ ಬಸುರಿ": "she is heavy with child",
    "ಬಲ್ಲಳ": "knows: 'Deyi Baiditi knows the medicine' (not the title Ballala)",
    "ದಂಡಿಗೆ": "a palanquin",
    "ಬೋವಿಗಳ": "the bearers of the palanquin",
    "ಅವಶ್ಯವಿಲ್ಲದ ಭವಿಷ್ಯ": "a fate that I have not asked for has come to me",
    "ಉಟ್ಟ ಉಡಿಗೆ": "in the very clothes she had on",
    "ಏಳ್ಮಲೆ": "the Seven Hills; seven handfuls of leaves",
    "ಮೂರ್ಮಲೆ": "the Three Hills; three handfuls of herbs",
    "ಅಟ್ಟ ಹತ್ತಿ": "climbed up to the loft",
    "ಕಾಣಿಕೆ": "an offering to the gods",
    "ಹೇಚಿ": "shy and shrinking",
    "ಮಗ್ಗುಲಲ್ಲಿ": "beside his bed",
    "ಒಂದು ಜೀವ": "this one life of mine",
    "ಬಸುರಿಂದ": "from the womb: 'once I came from my mother's womb; today let it be said that I came from yours'",
    "ಮಾನ ಮಾಡುವೆ": "I will do you an honour that nobody has done",
    "ಮಾಣಿಸಿದಳು": "stilled it with spells, cooled it with the leaves",
    "ಗಳಿಗೆಯಿಂದ": "from hour to hour",
    "ಎದೆಯಲ್ಲಿ ಇದ್ದದ್ದು": "what had been in his chest came down to his waist: the pain goes down through the body and out of it",
    "ನಡುವಿನಲ್ಲಿ": "in his waist",
    "ಭೂಮಿಗೆ ಬಿತ್ತು": "fell to the ground",
    "ಮೊದಲಿನ ಬಲ್ಲಾಳ": "the Ballala he had been before",
    "ಹೊಟ್ಟೆ ಸುಡಹತ್ತಿತು": "began to burn with envy",
    "ಹೊಟ್ಟೆಕಿಚ್ಚು": "envy",
    "ಮೈತುಂಬಿದ್ದನ್ನು": "that he had filled out, and was stronger than before",
    "ಅಪ್ಪಣೆಯಾಗಲಿ": "let it be ordered",
    "ಹುಬ್ಬುಗಳನ್ನು": "raising his eyebrows",
    "ಅಳಿದ ಜೀವ": "'Those who were not here when a life already lost had to be saved: are they needed only now?'",
    "ಯಜಮಾನಿ ಹೆಂಗಸು": "the lady of the house",
    "ಜೀವದಾನ": "the gift of life; 'what honour have they done her for the gift of a life?'",
    "ಬೆನ್ನುಹಾಕಿ": "who was walking away with her back to the hall",
    "ಇಕೊ": "Here!",
    "ತಳಿಗೆ": "a tray",
    "ವೀಳ್ಯದ ಹರಿವಾಣ": "the tray of betel leaves",
    "ಎಣ್ಣೆ ಓಲೆ": "these are jewels for a woman: ear studs, petal earrings, earrings shaped like thorns, a nose ring with a green stone",
    "ಸಂತಯಿಸಿದನು": "comforted her",
    "ಇದಾಳೆ": "'there is my daughter, Kinnidaru: and for her?'",
    "ಕೈಹಿಡಿಸಿ": "gave her in marriage to Payya Baidya at Panja when she was seven",
    "ಅಯನಕ್ಕೆ": "at the Ayana, the day on which the sun turns",
    "ಪಟ್ಟೆಯ ಸೀರೆ": "a silk sari",
    "ಕುತ್ನಿಯ ರವಕೆ": "a satin blouse",
    "ಕಂಬುಳದ ಗದ್ದೆ": "the Kambula field, the wet field where buffaloes are raced",
    "ಹೆರಿಗೆ ಬೇನೆ": "the pains of childbirth",
    "ತೆವರಿಯ": "on the bank of the field",
    "ಕೆಂದಾಳೆ": "a palm that bears red coconuts",
    "ಹಿಂದೆ ಹೇಳಿದ": "of whom we have told",
    "ಅಡ್ಡವಾಗಿ": "right across the way, without moving",
    "ಬಿಲ್ಲರ ಹೆಣ್ಣೊ": "'A Billava woman?' (the community she is of)",
    "ರಕ್ತದ ಕೊಬ್ಬೊ": "'Is it the fat in her blood?'",
    "ದುಡ್ಡಿನ ಸೊಕ್ಕೊ": "'Is it the pride of money?'",
    "ಉಸ್ಸೆಂದು": "heaved a sigh",
    "ನಾನೇ ಉಣ್ಣುವೆ": "'I myself shall eat what I have done', that is, bear it",
    "ನೋಡಿಯಾರು": "'my children will see to it'",
    "ಬೇನೆಯ ಸುದ್ದಿ": "the news that her pains had come",
    "ಅರೆಯಲ್ಲಿ": "in a room",
    "ಅವಳಿಜವಳಿ": "twin",
    "ಸೂತಕದ": "the days after a birth in which a family keeps apart",
    "ನಾಮಕರಣ": "the giving of the names",
    "ಬದಿಕಲ್ಲು": "the stone that stands beside the god: 'Live as the stone beside the god Koteshvara of the south lives'",
    "ಉತ್ತರ ಚೆನ್ನಿಗ": "'Live as the stone beside the god Chenniga of the north lives'",
    # the second part
    "ಕಾಲವಾದಳೊ": "whether she passed away in the course of nature, or died of a spell ..., is not known to this day: the storyteller does not say which",
    "ಮಾಡಿಸಿದರೆಂಬುದಾಗಿ": "which these two, people say, had together had put on her: hearsay, and no fact",
    "ಮಾಟದಿಂದ": "of a spell, black magic",
    "ಬಿಟ್ಟು ಹಾಕಲಿಲ್ಲ": "did not abandon",
    "ಸೋದರಮಾವ": "an uncle on their mother's side",
    "ಸೆರಗಿನಲ್ಲಿ ಹಾಕಿ": "laid them in the fold of his cloth, that is, gave them into his care",
    "ಸಾಕಣೆಗಾಗಿ": "for the bringing up of the children: he had a pot full of milk given, for the milk a cow, and if the cow went dry a buffalo",
    "ಮಂದರಿ": "a sleeping mat",
    "ಮಂದರಿ ಕೊಡಿಸಿ": "for the children to sleep on a mat, if the mat tore a blanket, if the blanket tore another mat: he had all this given, and sent the man home",
    "ಹಚ್ಚಡ": "a thick cotton blanket",
    "ಬೈಲು": "a field, open level land; ಆಟದ ಬೈಲು is the playing field",
    "ಬೈಲನ್ನು": "left the field at Anilaje: ಬೈಲು is a field, and is translated",
    "ಬೈಲಿನ": "of the field; 'the Kambula feast at the Anilaje field'",
    "ಬಿಲ್ಲಾಟ": "games with a bow; 'played now at ball, now with the bow'",
    "ಬಲ್ಲಿದರು": "the rich and mighty",
    "ಮಾತಿಗೆಮಾತು": "one word leads to another",
    "ಬರುತ್ತದಷ್ಟೆ": "'In a game one word leads to another, as everybody knows.'",
    "ಜಗಳಾಟ": "a quarrel: a play on words, the game (ಆಟ) turned into a quarrel (ಜಗಳಾಟ)",
    "ನೆಪವನ್ನು": "found a pretext for a quarrel",
    "ಕಳದ ಬಾಡಿಗೆ": "rent for the playing ground: 'You must pay rent for the ground,' said the one side; 'Before the game nobody agreed that there would be rent for the ground,' said Chennaya",
    "ಕಚ್ಚಾಡಿ": "they wrangled and wrangled",
    "ಚೆಂಡು ಮಾತ್ರ": "the ball, though, fell into the hands of Baiditi's children",
    "ಬರಿಯ ಕೈಯಿಂದ": "with empty hands",
    "ಮೋರೆಯನ್ನು": "the faces",
    "ಕಸಕೊಂಡು": "snatched it away",
    "ಕೈಯೆತ್ತಲಿಲ್ಲ": "did not raise a hand against him",
    "ಅಯ್ಯಾ": "'Sir!', said with respect to a man of rank",
    "ಕಟ್ಟಿಡಿ": "'Put the ball away well!', keep it safe",
    "ಹಿಂದೆರಳಿದನು": "turned back, went home",
    "ತಂದೇವು": "WE shall: 'the ball that you tore from our small hands we shall pull back with big hands and bring home—do not forget it!', the boys say of themselves",
    "ಅಲ್ಲಿಂದ ಇತ್ತ": "from then on",
    "ಮನಸ್ಸು ಸರಿಯಿಲ್ಲದೆ": "there was bad blood between the two houses",
    "ದೂರು": "a complaint",
    "ದೂರು ಹೋಗುತಿತ್ತು": "every now and then a complaint went to the chief's house",
    "ಅಂಗಳಕ್ಕೆ": "a quarrel because a chick of this house had hopped into their yard, a quarrel because a calf of that house had come near their field",
    "ವ್ಯಾಜ್ಯಗಳನ್ನು": "disputes: rather than settle such disputes again and again, it was better to part the two, the Ballala decided",
    "ತೊಂಡುತೊಳಸು": "squabbles and disorder: 'we shall never, never be free of your squabbles'",
    "ಸಾರ್ವದಾ": "for ever and ever",
    "ಮೇಲಿನ ಕಂಬುಳವು": "the upper Kambula field: 'the lower Kambula field goes to Buddhivanta, the upper one to the Billavas'",
    "ಗಡಿ ಬಿಡಿಸಿಕೊಟ್ಟು": "marked out the boundary for them",
    "ಗೋರುವ": "to plough a Kambula field and level its mud with oxen: 'ploughs'",
    "ಗೋರಬೇಕು": "'we must plough'",
    "ಗದ್ದೆಗೋರಿ": "after their field had been ploughed and levelled",
    "ಗೋರಿ ಮುಗಿದ": "had been ploughed and finished before his own field",
    "ಗೋರ ತೊಡಗಿದನು": "began to plough his field",
    "ಕಾಣಿಕ ಕೊಡಬೇಕು": "shall give him a gift, as a mark of respect",
    "ಕಟ್ಟುಮಾಡಿದನು": "made it a rule",
    "ಉಳುಕೊಂಡಿದ್ದರು": "stayed there",
    "ಕಿಚ್ಚು ಮಾತ್ರ": "the fire: 'the fire in his heart did not go out'",
    "ಬೇಯುತ್ತಲಿದ್ದ": "the hatred that had been simmering within came to the boil one day and ran over",
    "ಮುಹೂರ್ತ": "the lucky day and hour, which an astrologer names",
    "ಜೋಯಿಸ": "the astrologer",
    "ಕಾಯನ್ನು ಕೊಟ್ಟರು": "they gave a coconut as an offering to the astrologer's god",
    "ಹೂಂಕುಟ್ಟಿ": "grunted a yes and went on",
    "ಅವನ ತಲೆಯು": "as soon as Koti's head was out of his sight",
    "ಹರಕೆಯ": "the coconut that was promised to the god",
    "ದಾರಿಕಲ್ಲಿಗೆ": "broke it on a stone by the road",
    "ಕೊಬರಿ": "the white flesh of the coconut",
    "ಕೂಡಿಬರುತ್ತದಂತೆ": "'for your Kambula next Tuesday is the lucky day, he says'",
    "ಕೂಡಿಬಂತೇ": "'So tomorrow has turned out to be the lucky day for your Kambula too?'",
    "ಸುಳ್ಳೇ ಹೇಳಿದನು": "told them a lie",
    "ಬಾರದೆ ಹೋಗಲಿಲ್ಲ": "he could not help doubting Buddhivanta's words",
    "ನಾಡದು": "this coming Tuesday",
    "ಅಂತರಂಗದಲ್ಲಿ": "in his own heart",
    "ಬತ್ತದ ಬೀಜ": "the rice seed that lay in the loft",
    "ನನೆಹಾಕಿ": "put it in water to soak",
    "ಆಳುಬೇಕು": "'men are wanted for the Kambula tomorrow, oxen are wanted'",
    "ಎತ್ತು": "oxen, always more than one here",
    "ಅಟ್ಟಬೇಕು": "should drive them to a field",
    "ಸಾರಿದನು": "so he told everybody",
    "ಬಿಸಿಯಾಗಿ": "grew a little hot, that is, angry",
    "ಬೆಳ್ಳಿಮೂಡಿ": "when the morning star has risen and the light spreads",
    "ನೀರಿಗೆ": "to fetch water",
    "ಕಣ್ಣು ಕೆರಳಿಸಿ": "with angry eyes",
    "ಕೋಟಿ ಚೆನ್ನಯರ ಗದ್ದೆಯು": "Koti and Chennaya's field: they are two",
    "ಎರಡು ಸಾಲು": "had already been ploughed in two rows",
    "ಇಳಿಯಲಿಲ್ಲ": "no oxen had gone down into Buddhivanta's field",
    "ಕಿಡಿಕಿಡಿ": "he was beside himself with rage, he spat sparks",
    "ಕಟ್ಟೆಯಿಂದ": "from the raised bank on which he stood",
    "ಓಡಿಸುತ್ತ": "beating and beating the oxen that were yoked to the plough, he drove them on, and so began to plough his field",
    "ಹೆರವರ": "other people's",
    "ಏಟು ಎತ್ತಿನ": "the blow falls on the ox's back, but the pain is in our hearts",
    "ಸೇಡು": "a grudge",
    "ತೀರಿಸ ಬೇಕೇ": "'if you bear us a grudge, should you not take it out on us, instead of showing it on the poor oxen?'",
    "ಹಿಂಜರಿಯದೆ": "without flinching",
    "ಉಂಕಾರ": "only a grunt came out",
    "ಗೌಜಿ": "the noise and bustle",
    "ಊಟ ಮಾಡದವರಿಗೆ": "those who would not eat there were given tender coconuts to drink",
    "ಎಳನೀರು": "tender coconuts, whose water one drinks",
    "ಮರ್ಯಾದೆಯಿಂದ": "with due honour",
    "ಸಂಭ್ರಮವು": "the festive sowing of the seed",
    "ಬಿತ್ತವನ್ನು": "the seed: Buddhivanta's was carried in a palanquin, that of the Billavas in a basket",
    "ಕುಕ್ಕೆಯಲ್ಲಿಯೂ": "in a basket",
    "ಪೂಕರೆ": "a pole of plantain, decked with flowers, that is set up in the middle of the sown field: 'the decked plantain pole'",
}
