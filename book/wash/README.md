# The pictures of Night One, and how they are made

Ten watercolours, one for each moment of the part the app reads. They are drawn by code that an AI wrote: shapes, colours and the filters that turn a
flat shape into a wash. No picture-making model was used, and no picture of anybody else's. The same code gives the same picture every time.

```bash
.venv/bin/python -m book.wash                          # all ten, over the files the app reads
.venv/bin/python -m book.wash 03 07 --into /some/folder
.venv/bin/python -m book.wash paper stroke             # what the page needs: page/css/paper.webp and stroke.webp
```

It is free and nothing leaves the computer. It needs what `requirements-dev.txt` brings: Playwright with its Chromium, which lays the washes on, and
Pillow, which writes the file. The files are in `book/shyamchi_aai/pictures/night-01/`, 780 by 960 each.

| Picture | What is on it | Function |
|---|---|---|
| `01` | the ring at the ashram, Shyam speaking | `ashram` in `outdoors.py` |
| `02` | his mother ill, he at her side | `ill` in `indoors.py` |
| `03` | the banyan, seven women going round it | `tree` in `outdoors.py` |
| `04` | she takes his hand in hers | `hands` in `indoors.py` |
| `05` | children laughing, he with his head down | `laughed_at` in `outdoors.py` |
| `06` | he with the coconut behind the stove, she in the door | `stove` in `indoors.py` |
| `07` | Krishna drives the horses | `horses` in `outdoors.py` |
| `08` | she presses the end of her sari to her eyes | `weeping` in `indoors.py` |
| `09` | he at her feet, her hands in her lap: she has not answered yet | `at_her_feet` in `indoors.py` |
| `10` | he at her feet, her hand on his head | `hand_on_his_head` in `indoors.py` |

| File | What it does |
|---|---|
| `make.py`, `__main__.py` | the table of the pictures, the browser, the files; the command |
| `paper.py` | the paper and the paint: every brush is a filter here |
| `brush.py` | chance that is the same each time, colours, soft shapes, limbs, roots, leaves |
| `people.py` | how a person is laid down part by part, and the heads |
| `mother.py`, `children.py`, `others.py` | who is on them |
| `room.py` | the one room they live in, its lamp, mat and quilt |
| `stroke.py` | the one brush stroke beside the sentence that is being read |

What matters on a picture stands between 260 and 440 of its 480 px: on a low phone the sky is cut away first, and the last 24 px lie behind the panel.
`tests/test_wash.py` makes every picture again and holds it against its file. Who changes a drawing makes its file again with it.

## What the pictures add

Nobody who knows a house in the Konkan of 1900 has looked at them. No line of the book tells of these; they are made up:

- the wet cloth on the mother's brow, and the quilt of old saris
- the slates the children carry
- the shawls, caps and moustaches in the ring at the ashram, and the stick of the old woman at the tree
- the tall brass lamp of the last two
- the pennant on Krishna's chariot

The rooms, the clothes and the faces are guesses too, and many of the faces are alike.
