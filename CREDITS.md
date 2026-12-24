# Credits

## The book

- ***Shyamchi Aai*** ("Shyam's Mother") by **Sane Guruji** (Pandurang Sadashiv Sane), written in Marathi in 1933. The
  text of its first night comes from [Marathi Wikibooks](https://mr.wikibooks.org/wiki/श्यामची_आई): the contents page,
  revision 36402, and [Night One](https://mr.wikibooks.org/wiki/श्यामची_आई/रात्र_पहिली), revision 36416, both of
  6 September 2026, under [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/).
- The translations in `book/shyamchi_aai/` are made from that text by AI and are offered under the same licence,
  CC BY-SA 4.0. The MIT licence is for the code only.
- **No reader of these languages has checked the translations, and there are mistakes in them.** They are not the
  author's, nor Wikibooks'.

## The tools

- **[Sarvam AI](https://www.sarvam.ai)**: the voice is `bulbul:v4-flash` (speaker `aparna_en_companion`), the
  translation is `sarvam-105b`, and `saaras:v4` listens to check the recordings. All are called through Sarvam's own
  Python kit, [`sarvamai`](https://pypi.org/project/sarvamai/).
- **[HTTPX](https://www.python-httpx.org)**: the web client that kit is built on.
- **[FFmpeg](https://ffmpeg.org)**: joins the recorded lines into one file.
- **[pytest](https://pytest.org)**: runs the tests.
