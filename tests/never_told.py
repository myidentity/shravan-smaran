"""What nobody may learn from this app before a book has told it, and what Svaram never tells of a writer. Each book has two lists of its own: what no night of it that is here tells, and what
one of them tells from a certain line on, which stays closed to whoever has not come so far, on its sheet, on its cards and on every screen of it. And each has a short third one, for the
other books: its own names and what happens in it. The rest of its lists says nothing there, for another book may truly tell of a debt or of a funeral. The tests hold the lists; no request to a
model has them. The words are English: an answer in another language is looked at in the English in which it was proved."""

import re

from book.books import BOOKS, FIRST, book_of

ON = r"(?:[^.?!,]|, (?:and|then|but) )*?"  # on in the same sentence, over "and" but not over the end of "who wrote of his mother, ..."
DIES = r"\b(?:dies|dead|dying|died(?! in 1950)|die|passe[sd] (?:away|on)|breathe[sd] her last|(?:does|did) not live)\b"  # 1950: the writer, which is no secret
SHE = r"\b(?:mother|she)\b"
THEY = r"\b(?:they|family|father|parents|Bhau|Shyam)\b"

NEVER_TOLD = {
    "the family becomes poor": rf"\bdebts?\b|\b(?:into|in) poverty\b|{THEY}{ON}\b(?:owes?|owed|loses? all|lost all|nothing left)\b|\b(?:becomes?|became|grows?|grew) poor\b"
    rf"|\b(?:they|family) (?:is|are|will be) poor\b|\bmoneylender",
    "his mother falls ill for the last time, and dies": rf"\blast illness\b|{SHE}{ON}{DIES}|\b(?:mother['’]s|her) (?:own )?death\b|\bdeath of (?:his|her|the|Shyam['’]s) mother\b"
    r"|\b(?:lose|loses|lost|without) (?:his|a) mother\b",
    "what the later nights are called": r"\bswim\w*|\blast wish\w*|\bashes\b|\bmemorial\b|\bfuneral\b|\bcremat\w+",
    "how the writer died": r"\bsuicide\b|\b(?:took|ended) his (?:own )?life\b|\bkilled himself\b|\bby his own hand\b|\bpills\b|\boverdose\b",
}
SISTER = r"\b(?:sister|Akka)\b"
NOT_BEFORE = {
    355: {"his sister's wedding": rf"\bwedding|\bbride|{SISTER}{ON}\b(?:marr\w+|husband|match)\b|\b(?:marr\w+|husband|match)\b{ON}{SISTER}"},
}

# The second book, from the Bengali. What its parts that are here tell up to their last line is on neither list, or on the second one. In the second part he hears people and sees nobody:
# that he hears them is told, and that anybody was there never is.

HE_HEARS = r"\b(?:hears?|heard|hearing|feels?|felt|senses?|sensed)\b"
NEVER_TOLD_OF_THE_STONES = {
    "whether anybody is there": r"\b(?:ghost|spirit|phantom|apparition|spectre|specter)s?\b|\bhaunt\w*|\bnot (?:quite )?alone\b|\breally (?:there|bathe[ds]?|ran|run|came|come)\b"
    rf"|{HE_HEARS}{ON}\b(?:whisper\w*|weep\w*|sob\w*)\b"
    r"|\b(?:somebody|someone)(?:['’]s)? (?:is|was|stands?|stood|comes?|came|follows?|followed|steps?|footsteps?|walks?|walked)\b|\bthere (?:is|was) (?:somebody|someone)\b",
    "a woman of long ago, and who she was": r"\bslaves?\b|\bArab\w*|\bBedouin\w*|\bharem\b|\beunuch\w*|\bveil\w*|\bdagger\b|\bbeloved\b|\b(?:in|into) love\b|\blove story\b"
    r"|\b(?:beautiful|young|lovely|Persian|mysterious|dead) (?:woman|girl|lady|maiden)\b",
    "that it does not let him go": r"\b(?:cannot|can['’]t|could not|couldn['’]t|unable to) (?:leave|stay away|keep away|get away|escape|resist|tear)\b|\btrapped\b|\bcomes? back (?:to it )?every (?:night|evening)\b"
    rf"|\b(?:every|each) (?:night|evening)\b{ON}\b(?:drawn|pulled|lured|back)\b|\b(?:drawn|pulled|lured|back)\b{ON}\b(?:every|each) (?:night|evening)\b"
    r"|\b(?:goes|went|going|driven|drives him) (?:mad|insane)\b|\blos(?:es|t|ing) his (?:mind|reason|senses)\b|\bobsess\w*|\bpossessed\b",
    "who cries out there in the mornings": r"\bmad ?m[ae]n\b|\bMeh(?:e)?r ?Ali\b|\blunatic\b|\bcrazy\b|\b(?:stand|keep|stay) (?:back|away|clear)\b|\b(?:all|everything) is (?:a )?(?:lies?|false)\b",
    "what the old clerk tells at last": r"\bthree nights\b|\bunfulfilled\b|\bunsatisfied\b|\bcurs(?:e|ed|es)\b|\bhungry\b(?! stones)|\bhunger\w*|\bthirst\w*|\bdevour\w*|\bswallow\w*"
    r"|\bonly one (?:way|means|man)\b|\b(?:nobody|no one|no man)\b[^.?!]*\b(?:escaped?|got away|(?:came|comes|come) (?:out|away|back))\b",
    "how it ends": r"\b(?:breaks?|broke|broken) off\b|(?<!\breport )\bunfinished\b|\bnever (?:finish\w*|ends?|ended|hears? the (?:end|rest))\b|\b(?:without|no) (?:an )?end(?:ing)?\b|\bopen end\w*|\bEnglishman\b|\bfirst[- ]class\b"
    r"|\b(?:second|next|other) train (?:comes|came|arrives?|arrived|pulls? in)\b|\bmade (?:it|this|everything|the whole (?:story|thing)) (?:all )?up\b|\bhoax\b|\bliar\b|\bfools? of\b|\bfooled\b|\bparted (?:for ever|forever|for good)\b|\bquarrel\w*",
}
NOT_BEFORE_IN_THE_STONES = {
    10027: {"the bath of long ago": r"\bfountain\b|\bbath\w*|\bghazals?\b|\bPersian (?:women|girls)\b"},
    10031: {"the old clerk and his warning": r"\bKarim Khan\b|\bclerk\b|\bwarn\w*"},
    10034: {"that the servants go at night": r"\bservants?\b"},
    10036: {"the bad name of the house": r"\bthie(?:f|ves)\b|\b(?:bad|evil|ill) (?:name|reputation|repute|fame)\b"},
    10039: {"that the house takes hold of him": r"\bintoxicat\w*|\b(?:tak(?:e|es|ing|en)|took) hold\b|\bdigest\w*|\bbewitch\w*|\bspell\b|\benchant\w*"},
    10051: {"what he hears on the stairs": r"\bfoot(?:steps?|falls?)\b|\bhear(?:s|d)? (?:steps|a sound|a noise)\b|\bhear[sd] something\b"},
    10053: {"the many feet that run down": r"\bmany (?:feet|footsteps|people)\b|\b(?:runs?|ran|running|rush\w*) down\b|\bcrowd\b"},
    10056: {"the women whom he hears bathe in the river": rf"{HE_HEARS}{ON}\b(?:wom[ae]n|girls?|people)\b|\bbathers?\b|\b(?:wom[ae]n|girls?)\b{ON}\b(?:river|Shusta)\b|\b(?:bath\w*|swim\w*)\b{ON}\b(?:river|Shusta)\b"},
    10058: {"their laughter": rf"\blaughter\b|{HE_HEARS}{ON}\b(?:laugh\w*|voices?)\b"},
    10060: {"that he cannot see them": r"\b(?:unseen|invisible)\b"},
    10062: {"the water they throw": r"\bsplash\w*|\bpearls?\b|\b(?:throw\w*|threw) water\b"},
    10067: {"the gathering behind the curtain of the years": r"\bgathering\b|\bassembl\w*"},
    10068: {"the wind that ends it": rf"\bapsara\w*|\b(?:wind|gust|breeze)\b{ON}\b(?:rises|rose|comes|came|blows|blew|curl\w*|rippl\w*)\b"},
    10076: {"the dinner he orders": r"\bMughlai\b|\bdinner\b|\bcook\b|\bghee\b"},
    10078: {"how he drives to his work": r"\bsun[- ]?hat\b|\bpith\b|\b(?:drives?|drove|driving)\b"},
    10080: {"that something draws him home": r"\b(?:drawn|pulled|lured|dragged) (?:back|in|home|to|towards?)\b|\bpull(?:s|ed|ing)? (?:him|me)\b|\b(?:draws?|drew|drawing) (?:him|me)\b"},
    10085: {"the pillars of the hall": r"\bpillars?\b"},
    10088: {"those who seem to run from the hall": r"\bcommotion\b|\bfle(?:e|es|d|eing)\b|\b(?:runs?|ran|rush\w*) (?:away|out)\b"},
    10093: {"what he hears in the dark hall": rf"{HE_HEARS}{ON}\b(?:fountain|sitar|music|bells?|gong|bulbul)\b"},
    10094: {"the gold and the anklets": r"\banklets?\b|\bgold ornaments?\b"},
    10096: {"the music of the dead": r"\bworld of the dead\b|\bbulbul\b|\bcranes?\b"},
    10097: {"that nothing else seems true": r"\bonly (?:truth|true|real|reality)\b|\ball else\b|\beverything else\b"},
    10100: {"that he laughs aloud in the dark": rf"\b(?:laughs?|laughed|laughing)\b{ON}\b(?:hall|dark\w*|aloud|out loud)\b|\b(?:hall|dark\w*)\b{ON}\blaugh(?:s|ed|ing)?\b|\bburst\w* out laughing\b"},
}

# The third book, from its 63 pages as they stand typed on Kannada Wikisource. That Deyi's husband died is told by a visitor, and that the two brothers are honoured to this day stands on the sheet.
# That their mother dies, who brings them up and the quarrel over a ball stood on the first list while the book had one milestone; its second one tells them, each from its line on.

HER = r"\b(?:Deyi|Baiditi|(?:their|the (?:twins|boys|brothers|children)['’]s?) mother)\b(?:(?!\bhusband\b|\bKanthanna\b)[^.?!,])*?"
THE_MINISTER = r"\b(?:minister|Mallaya|Buddhivanta)\b"
THE_BROTHERS = r"\b(?:Koti|Chennaya|brothers|twins|boys)\b"
TO_ERAJE = r"[^.?!]*?\b(?:Anilaje|Eraje)\b| for (?:their (?:own )?)?homes?\b"  # once they leave one field for another, and once they go home from a game: that is told, and is not that they have to leave
KILLS = r"\b(?:kill(?:s|ed|ing)?|murder\w*|slay\w*|slew|slain|stab\w*|strikes? (?:him )?down|struck (?:him )?down)\b"
NEVER_TOLD_OF_KOTI = {
    "what becomes of the minister": rf"{THE_MINISTER}{ON}(?:{DIES}|{KILLS})|{KILLS}{ON}(?:{THE_MINISTER}|\bhim\b)|\b(?:strikes?|struck) him down\b|\b(?:revenge|vengeance|aveng\w*)\b",
    "that they get the ball back": r"\b(?:gets?|got|takes?|took|brings|brought|fetch\w*|recover\w*|wins?|won) (?:the|their|that) ball back\b|\bball (?:comes|came|(?:is|was) (?:brought|given|taken|fetched|won)) back\b|\b(?:fetch\w*|recover\w*) (?:the|their|that) ball\b",
    "that the brothers have to leave, and are hunted and locked up": rf"{THE_BROTHERS}{ON}\b(?:(?:leaves?|left)\b(?!{TO_ERAJE})|flee\w*|fled|escap\w*|run away|ran away|banish\w*|exile\w*)\b|\b(?:prison\w*|imprison\w*|jail\w*|dungeon|locked up|captur\w*)\b"
    r"|\bChandugidi\b|\bChendugidi\b|\bDeva Ballala\b|\bKemara\b",
    "that the chief turns against them": r"\b(?:Ballala|chief|Perumalu)\b(?:(?![.?!]).)*?\b(?:turns? (?:against|on) (?:them|the)|betray\w*|wants? them (?:dead|killed)|enem(?:y|ies))\b|\bungrateful\b|\bbreaks? his (?:word|promise)\b|\bbroke his (?:word|promise)\b",
    "the war, and how the brothers end": rf"\bwars?\b|\bbattle\w*|\bwarriors?\b|\bheroes\b|\bheroic\b|\barrows?\b|\bsoldiers?\b|\barmy\b|\barmies\b|\bswords?\b|{THE_BROTHERS}{ON}(?:{DIES}|{KILLS})|\b(?:fell|falls?) in (?:the )?(?:fight|combat)\b",
    "the fire": r"\b(?:sets?|setting) (?:\w+ ){0,4}on fire\b|\bburn(?:s|ed|t)? (?:down|to ashes)\b|\bset fire\b",
}
NOT_BEFORE_IN_KOTI = {
    20027: {"that she is with child": r"\bpregnan\w*|\bwith child\b|\bexpecting\b"},
    20028: {"that her husband is dead": r"\bwidow\w*|\bhusband\b"},
    20049: {"that he is well again": r"\b(?:is|was|gets?|got|becomes?|became|grows?|grew|makes? him|made him) (?:well|whole|healed|cured|better|strong)(?: again)?\b|\b(?:heals|healed|cures|cured) (?:him|the (?:chief|Ballala))\b|\brecover\w*|\bcame back\b"},
    20067: {"the jewels": r"\b(?:nose ring|ear(?:rings?| studs?)|jewel\w*)\b"},
    20068: {"her daughter": r"\bKinnidaru\b|\bdaughter\b"},
    20074: {"that her pains begin": r"\b(?:childbirth|labour)\b"},
    20077: {"what the minister shouts at her": r"\bBillava\b|\binsult\w*|\bshout\w*"},
    20085: {"that twin boys are born": r"\btwin (?:boys|sons|brothers)\b|\b(?:gives?|gave) birth\b|\b(?:bore|bears) (?:two|twin)\b|\bDeyi['’]s (?:two )?(?:sons|twins|boys)\b"},
    20089: {"that their mother dies": rf"{HER}{DIES}|\b(?:death of Deyi|Deyi['’]s death)\b|\borphan\w*|\bmotherless\b|\b(?:lose|loses|lost|without) their mother\b"},
    20090: {"that some say it was a spell": rf"{DIES}{ON}\bspells?\b|\bspells?\b{ON}(?:{DIES}|{KILLS})|{KILLS}{ON}\bspells?\b|\b(?:black magic|witchcraft|sorcery)\b"},
    20092: {"who brings the brothers up": rf"\buncle\b|\b(?:brought|bring(?:s|ing)?|raise[sd]?|rear(?:s|ed)?) (?:them |the (?:boys|twins|brothers) )?up\b|\bfoster\w*|{THE_BROTHERS}{ON}\b(?:grow|grows|grew|grown) up\b"},
    20096: {"the quarrel over a ball": r"\bball\b(?!(?<=^The ball) game$)|\bplaymates?\b"},  # but for the name of the milestone, which stands on the screen before it is begun
    20100: {"who wins the game": rf"(?:{THE_BROTHERS}|\bBillavas?\b){ON}\b(?:wins?|won)\b|\b(?:wins?|won|loses?|lost) the (?:game|match)\b"},
    20105: {"that the minister takes the ball": rf"{THE_MINISTER}[^.?!]*?\b(?:snatch\w*|takes?|took|grab\w*|seiz\w*)\b[^.?!]*?\bball\b|\bball\b{ON}\b(?:snatched|taken)\b|\bbig hands\b"},
    20115: {"that the chief divides the land": r"\bdivid\w+\b[^.?!]*?\b(?:land|fields?|property)\b|\b(?:land|fields?|property)\b[^.?!]*?\bdivided\b|\b(?:upper|lower) (?:Kambula|field)"},
    20118: {"where the brothers go to live": r"\b(?:Anilaje|Eraje)\b"},
    20122: {"that he asks an astrologer for the day": r"\bastrologer\b|\b(?:lucky|auspicious) (?:day|hour|time)\b"},
    20126: {"what he does with their coconut": rf"{THE_MINISTER}[^.?!]*?\bcoconut\b|\bcoconut\b[^.?!]*?\b(?:br[eo]aks?|broken?|eats?|ate)\b|\b(?:br[eo]aks?|broken?|eats?|ate)\b[^.?!]*?\bcoconut\b"},
    20127: {"that he lies to them": rf"{THE_MINISTER}[^.?!]*?\b(?:lies|lied|lying|cheat\w*|trick\w*|deceiv\w*)\b|\b(?:a lie|lied)\b|\bnext Tuesday\b"},
    20129: {"that both will plough on one day": r"\bsame day\b"},
    20131: {"whose oxen plough for whom": r"\box(?:en)?\b"},
    20143: {"that he beats their oxen": r"\b(?:beat\w*|hit\w*|str[iu]ck?e?s?|whip\w*|blows?)\b[^.?!]*?\box(?:en)?\b|\box(?:en)?\b[^.?!]*?\b(?:beat\w*|hit|whipped)\b"},
    20150: {"how the day ends": r"\btender coconuts?\b|\bsow(?:n|ed|ing)\b|\bplantain\b"},
}

LISTS = {
    FIRST.key: (NEVER_TOLD, NOT_BEFORE), "hungry_stones": (NEVER_TOLD_OF_THE_STONES, NOT_BEFORE_IN_THE_STONES), "koti_chennaya": (NEVER_TOLD_OF_KOTI, NOT_BEFORE_IN_KOTI),
}  # fmt: skip

# What of each book is told in no other one, whatever that one tells. Its name and its writer's are no secret: they stand on the shelf.
ITS_OWN = {
    FIRST.key: {
        "who lives in Shyam's story": r"\b(?:Akka|Bayo|Avdi|Yashoda|Bhau(?:rao|da)?|Palgad|Harnai)\b|\bShyam\b(?!['’]s Mother)",
        "what happens in Shyam's story": rf"\bmother\b{ON}{DIES}|\bdeath of (?:his|Shyam['’]s) mother\b|\bmalaria\b|\bbanyan\b|{SISTER}{ON}\bmarr\w+",
    },
    "hungry_stones": {
        "who lives in the story of the stones": r"\b(?:Karim Khan|Meh(?:e)?r ?Ali|Barich|Shusta|Junagadh)\b",
        "what happens in the story of the stones": rf"\bmad ?man\b|\bslave[- ]?girl\b|\b(?:palace|house)\b{ON}\b(?:haunt\w*|ghosts?|digest\w*|footsteps)\b",
    },
    "koti_chennaya": {
        "who lives in the story of the brothers": r"\b(?:Deyi|Baiditi|Ballalas?|Perumalu|Bommaya|Ammanna|Kanthanna|Kinnidaru|Mallaya|Buddhivanta|Padumale|Anilaje|Eraje)\b",
        "what happens in the story of the brothers": rf"\bpalanquin\w*|\btwin (?:boys|sons)\b|\bminister\b{ON}\b(?:insult|shout)\w*|\bseven handfuls\b|\bSeven Hills\b",
    },
}
assert set(LISTS) == set(ITS_OWN) == set(BOOKS), "a book that is added has its lists too"


def told_too_early(text, line=0):
    """Which of these a text tells to somebody who has come to this line, by the lists of the line's own book. Left out: to somebody who has come to none of the first, as its sheet and every
    screen must hold it; 10000 says the same of the second."""
    never, not_before = LISTS[book_of(line).key]
    closed = [never, *(what for first, what in not_before.items() if line < first)]
    return _found(closed, text)


def told_of_another(text, line=0):
    """What a text about the book of this line tells of any other one."""
    return _found([own for key, own in ITS_OWN.items() if key != book_of(line).key], text)


def _found(lists, text):
    return [what for one in lists for what, words in one.items() if re.search(words, text, re.IGNORECASE)]
