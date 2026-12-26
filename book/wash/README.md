# The pictures of the books, and how they are made

Ten watercolours of Night One of *Shyamchi Aai*, twelve of its Night Two, and twelve of the first part of *The Hungry Stones*, one for each
moment of the part the app reads. They are drawn by code that an AI wrote: shapes, colours and the filters that turn a flat
shape into a wash. No picture-making model was used, and no picture of anybody else's. The same code gives the same picture every time.

```bash
.venv/bin/python -m book.wash                          # all ten of Night One, over the files the app reads
.venv/bin/python -m book.wash --night 2                # all twelve of Night Two
.venv/bin/python -m book.wash --book hungry_stones     # all twelve of The Hungry Stones
.venv/bin/python -m book.wash 03 07 --night 2 --into /some/folder
.venv/bin/python -m book.wash paper stroke             # what the page needs: page/css/paper.webp and stroke.webp
```

It is free and nothing leaves the computer. It needs what `requirements-dev.txt` brings: Playwright with its Chromium, which lays the washes on, and
Pillow, which writes the file. The files are in `pictures/` in each book's own folder, a folder for each night, 780 by 960 each.

## Night One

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

## Night Two

| Picture | What is on it | First at line | Function |
|---|---|---|---|
| `01` | the ring again, and it is night; one of them has asked | 355 | `ring_by_night` in `evenings.py` |
| `02` | a row of bullock carts on the way to the harbour, Shyam and his mother on the first | 364 | `carts` in `coast.py` |
| `03` | no jetty: boatmen carry people through the water to the boat, Shyam among them | 370 | `carried` in `coast.py` |
| `04` | the coconut palms at the shore, the sea, the old fort | 378 | `palms` in `coast.py` |
| `05` | the lighthouse on its high hill, its red lamp turning | 382 | `red_lamp` in `coast.py` |
| `06` | the moon over the sea, a hundred moons on the water, a boat being rowed | 393 | `many_moons` in `coast.py` |
| `07` | in the rowing boat, his mother and his aunt, each with her little one | 416 | `two_mothers` in `aboard.py` |
| `08` | from the boat: the lights of the shore and the carts, far out the steamer with its lamp | 428 | `steamer_far_out` in `coast.py` |
| `09` | the aunt's child cries, and heads turn | 433 | `crying` in `aboard.py` |
| `10` | his mother has given her own child to a servant and holds out her arms | 452 | `give_him_to_me` in `aboard.py` |
| `11` | she nurses the aunt's child, and he is quiet | 454 | `nursing` in `aboard.py` |
| `12` | at home, years later: she tells it to Shyam | 460 | `she_tells_it` in `evenings.py` |

No picture comes before the line that has told the last thing on it: `tests/test_wash_night_two.py` names that line for each. His mother's own child has a
yellow cap on every picture, the aunt's a red one.

## The Hungry Stones

| Picture | What is on it | First at line | Function |
|---|---|---|---|
| `01` | the train on the dry plain, by day | 10001 | `the_train` in `shusta.py` |
| `02` | in the compartment: the stranger talks, the two kinsmen listen | 10003 | `in_the_compartment` in `talks.py` |
| `03` | the waiting room at half past ten at night, one lamp; he talks | 10016 | `waiting_room` in `talks.py` |
| `04` | the river Shusta winds down through a great wood under lonely hills | 10023 | `river_through_the_wood` in `shusta.py` |
| `05` | the white palace at the foot of the hills, alone over its stair | 10024 | `alone_at_the_foot_of_the_hills` in `barich.py` |
| `06` | the bath some two hundred and fifty years ago: the fountain, young women at the water, a sitar | 10028 | `bath_long_ago` in `halls.py` |
| `07` | the same bath now, dry and empty | 10029 | `bath_today` in `halls.py` |
| `08` | the old clerk at his ledgers warns him | 10031 | `the_warning` in `talks.py` |
| `09` | the servants go down the stair before it is night | 10034 | `servants_leave` in `barich.py` |
| `10` | empty rooms one behind the other by night, and his lamp | 10038 | `rooms_in_the_dark` in `halls.py` |
| `11` | he sits in a long chair on the lowest step; the thin river, the sand across it, pebbles under the water | 10046 | `on_the_lowest_step` in `shusta.py` |
| `12` | the whole stair up to the palace, and nobody | 10052 | `nobody_on_the_stair` in `barich.py` |

Two come back by ear: `07` at line 10037, where the palace is said to be deserted, and `05` at line 10043, where the evening by the river begins.
`tests/test_wash_stones.py` names for each the line that has told the last thing on it, and looks that nobody is on those where the book says there is nobody.

## The programs

| File | What it does |
|---|---|
| `make.py`, `__main__.py` | the table of the pictures, the browser, the files; the command |
| `paper.py` | the paper and the paint: every brush is a filter here |
| `brush.py` | chance that is the same each time, colours, soft shapes, limbs, roots, leaves |
| `people.py` | how a person is laid down part by part, and the heads |
| `mother.py`, `children.py`, `others.py`, `passengers.py` | who is on them |
| `room.py` | the one room they live in, its lamp, mat and quilt |
| `shore.py` | what the pictures by the sea stand on: the sky by night, the sea, the moon on the water, palms, lighthouse, fort |
| `boats.py`, `carts.py` | the rowing boats and their men, the steamer; the bullocks and their carts |
| `white_palace.py` | what the pictures of The Hungry Stones stand on: the dry hills, the palace, its stair, the wood, by day and at dusk |
| `barich.py`, `halls.py`, `shusta.py`, `talks.py` | its pictures: before the palace, inside it, in the open country, and where people talk |
| `travellers.py`, `bathers.py` | who is on them |
| `lights.py` | the brass lamp, the lanterns, and the light round them |
| `stroke.py` | the one brush stroke beside the sentence that is being read |

What matters on a picture stands between 260 and 440 of its 480 px: on a low phone the sky is cut away first, and the last 24 px lie behind the panel.
`tests/test_wash.py` and `tests/test_wash_stones.py` make every picture again and hold it against its file. Who changes a drawing makes its file again with it.

## What the pictures add

Nobody who knows a house, a harbour or a boat in the Konkan of 1900 has looked at them, and nobody who knows a palace, a railway or an office in the
Hyderabad of 1890. No line of the books tells of these; they are made up.

In Night One:

- the wet cloth on the mother's brow, and the quilt of old saris
- the slates the children carry
- the shawls, caps and moustaches in the ring at the ashram, and the stick of the old woman at the tree
- the tall brass lamp of the last two
- the pennant on Krishna's chariot

In Night Two:

- that Shyam and his mother sit on the first cart, under its roof of mats; the bundles people carry on their heads
- that Shyam is one of those a boatman carries, and that it is dusk
- how the fort and the lighthouse look, the bushes on the hill, and that the lamp throws two beams
- the caps of the two little ones, and the sari the aunt has drawn over her head
- where everybody sits in the boat, that Shyam sits near his mother, and that heads turn when the child cries
- the turban of the servant
- the red funnel and the two masts of the steamer
- the lamp, the mat and the moon in the window of the last one, and her hand on his shoulder

In The Hungry Stones:

- the shape and the colours of the train, the hills and trees it passes, the telegraph along the line
- what the stranger wears: the book says only that by his dress one takes him for a Muslim of the west country. The
  green coat, the tall cap of black lambskin and the beard are made up
- the coats, the shawl and the spectacles of the two kinsmen; the trunk and the roll of bedding they travel with
- the clock and the barred window of the waiting room, and that he raises a finger as he tells
- how the palace looks: its domes, its two rows of arches, its corner towers;
  the two walls beside the stair and their round posts. Fewer steps are drawn than the hundred and fifty of the book
- in the bath, the arches with their scalloped edge, the garden behind them, the lotus of the fountain, how many young women there are and
  what they wear, the petals on the water; now, the cracks and the dry leaves
- the clerk's beard, cap, spectacles and low desk, the shelves with papers tied in red cloth, the bales of cotton; the blue coat of him who is
  warned, and the pith hat on his knee
- that the servants are five, their turbans, bundles and lanterns
- the folding table with a ledger and the lamp in the room by night
- the pith hat beside the long chair; how the chair is made

The rooms, the clothes and the faces are guesses too, and many of the faces are alike.
