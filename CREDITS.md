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
  translation is `sarvam-105b`, `saaras:v4` listens to a question and checks the recordings,
  `sarvam-105b-conversations` writes Svaram's answers, and `sarvam-prism` judges them. They are called through Sarvam's
  own Python kit, [`sarvamai`](https://pypi.org/project/sarvamai/), and, live, through LiveKit's
  [Sarvam plugin](https://pypi.org/project/livekit-plugins-sarvam/).
- **[LiveKit](https://livekit.io)** (Apache 2.0): the calls. Its Python packages `livekit`, `livekit-api` and
  `livekit-agents`, and in the browser [`livekit-client`](https://www.npmjs.com/package/livekit-client) 2.26.3, fetched
  from jsDelivr with its integrity hash.
- **[aiohttp](https://docs.aiohttp.org)**: the server. **[HTTPX](https://www.python-httpx.org)**: the web client that
  Sarvam's kit is built on.
- **[FFmpeg](https://ffmpeg.org)**: joins the recorded lines into one file.
- **[pytest](https://pytest.org)**, with [pytest-asyncio](https://pypi.org/project/pytest-asyncio/), runs the tests, and
  **[Playwright](https://playwright.dev/python/)** drives the pretend phones in them.

## The letters

From [Google Fonts](https://fonts.google.com), each under the SIL Open Font License. For the buttons the **Anek** family by
Ek Type: Anek Latin and Anek Kannada, and on a club's first screen, which names eight languages, also Anek Devanagari, Bangla,
Gujarati, Tamil and Telugu. For the book's lines **Tiro Kannada** and **Tiro Devanagari Marathi** by Tiro Typeworks. For the large
words of whoever reads alone **Young Serif** by Bastien Sozeau, and **Noto Serif Kannada** by Google.
