# Shravan<br>Smaran

*listen, remember*

A book club that works like an online call. You will be able to read alone, or share a link and agree on a time.
Svaram, an AI reader, will read the book aloud to each person in their own language, while everyone sees where the
others are. After any talk, "Aamele?" (Kannada for "and then?") will bring the reading back.

Being built for the Sarvam Year-End Hackathon, 25 to 29 December 2026, on the track Read More Books.

## What is being built

These three are the heart of the app. **None of them works yet.**

1. **Stop and ask.** Stop the reading and talk with the book, one question after another, in private. Svaram answers
   from the story up to the line you have reached.
2. **A club with no homework.** Nobody prepares anything. People bring a memory or an opinion. When someone has a
   fact of the story wrong, Svaram puts it right for everyone, with the book's own line, and otherwise stays quiet
   unless it is asked.
3. **Smaran.** Small cards that make themselves from what you read and talked about, and come back a few days later
   so that you remember.

## Built so far

- **25 December:** Svaram says a sentence aloud, and a sentence is put into another language. Then the first night of
  *Shyamchi Aai* as 354 numbered lines, translated by AI and recorded line by line: the whole night in English, Kannada
  and Telugu, its second part also in Marathi, Hindi, Tamil, Bengali and Gujarati. A machine's ear listened to every other
  line at the second where it should start: 777 of 786 matched, and the nine that did not are
  [named](book/shyamchi_aai/README.md#what-the-machines-ear-found).

## Run it

You need Python 3.11 or later and your own [Sarvam](https://www.sarvam.ai) key.

```bash
git clone https://github.com/myidentity/shravan-smaran && cd shravan-smaran
python3 -m venv .venv && .venv/bin/pip install -r requirements.txt
SARVAM_API_KEY=your-key .venv/bin/python -m book.say --lang en --out hello.wav "Shravan Smaran. Listen, remember." --yes
```

The last one writes `hello.wav` and costs about 7 paise. To put a sentence into another language:

```bash
SARVAM_API_KEY=your-key .venv/bin/python -m book.translate --lang kn "Shravan Smaran. Listen, remember." --yes
```

Without `--yes` a command sends nothing: it shows what it would send and what that would cost, and needs no key.
The languages are `mr` Marathi, `en` English, `kn` Kannada, `hi` Hindi, `ta` Tamil, `te` Telugu, `bn` Bengali and
`gu` Gujarati.

The book has commands of its own, in the order they are run in
[book/shyamchi_aai](book/shyamchi_aai/README.md). They need [FFmpeg](https://ffmpeg.org) on the machine. Seven lines of
the night in English, then in Kannada, are in [sample.m4a](book/shyamchi_aai/sample.m4a); all other sound is made by
the commands and stays out of git.

The tests send nothing to Sarvam and cost nothing:

```bash
.venv/bin/pip install -r requirements-dev.txt && .venv/bin/python -m pytest
```

## Which file uses which Sarvam product

| File | Product | What for |
|---|---|---|
| `book/say.py`, `book/record.py` | `bulbul:v4-flash` | says a sentence, and every line of the book, in Svaram's voice |
| `book/translate.py`, `book/text.py` | `sarvam-105b` | puts a sentence, and the book, into another language, and reads its own work again |
| `book/find_names.py` | `sarvam-105b` | finds the book's names and spells each in eight scripts |
| `book/ear.py` | `saaras:v4` | hears whether a line starts at its second, for every other line |

All go through `book/sarvam.py`, by Sarvam's own `sarvamai` kit. The prices are in `book/prices.py`.

## What does not work yet

Everything else: there is no page, no club, no call, no cards, and nothing plays the book yet. The translations are
made by a machine and read again by a machine. **No reader of these languages has checked them, and there are mistakes
in them.** Nobody has listened to the recordings from beginning to end.

## Where things are

| Folder | What it is for |
|---|---|
| `book/` | the texts, the names, and the scripts that make text and sound |
| `server/` | the page's server, the web socket, the store (empty) |
| `worker/` | Svaram in a room (empty) |
| `page/` | what the browser gets (empty) |
| `tests/` | the tests |

## Licence

The code is [MIT](LICENSE). Credits are in [CREDITS.md](CREDITS.md).

Built with [Claude Code](https://claude.com/claude-code).
