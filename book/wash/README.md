# The pictures of the books, and how they are made

Ten watercolours of Night One of *Shyamchi Aai*, twelve of its Night Two, twelve of the first part of *The Hungry Stones* and eleven of its second, one for each
moment of the part the app reads. They are drawn by code that an AI wrote: shapes, colours and the filters that turn a flat
shape into a wash. No picture-making model was used, and no picture of anybody else's. The same code gives the same picture every time.

```bash
.venv/bin/python -m book.wash                          # all ten of Night One, over the files the app reads
.venv/bin/python -m book.wash --night 2                # all twelve of Night Two
.venv/bin/python -m book.wash --book hungry_stones     # all twelve of the first part of The Hungry Stones; with --night 2 the eleven of the second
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

## The Hungry Stones, its second part

| Picture | What is on it | First at line | Function |
|---|---|---|---|
| `01` | he sits again in his long chair on the lowest step; the sun is gone | 10053 | `he_sits_again` in `evening_river.py` |
| `02` | the river in the evening, and nobody | 10056 | `the_river_and_nobody` in `evening_river.py` |
| `03` | the edge of the wood, where the crickets are | 10065 | `edge_of_the_wood` in `evening_river.py` |
| `04` | the wind: the water waves like long hair, the trees bend | 10069 | `the_wind_comes` in `evening_river.py` |
| `05` | the pot over the fire, the ghee and four spices for a good dinner | 10076 | `for_a_good_dinner` in `kitchen.py` |
| `06` | in the morning he drives himself to his work | 10078 | `to_his_work` in `tamtam.py` |
| `07` | home in the dusk, on the road under its trees, the palace at its end | 10083 | `road_home` in `tamtam.py` |
| `08` | the great hall: three rows of pillars, carved arches | 10085 | `the_great_hall` in `great_hall.py` |
| `09` | the hall at dusk, its doors and windows open, and nobody | 10090 | `all_its_doors` in `great_hall.py` |
| `10` | he stands small between the pillars, in the dark | 10093 | `alone_among_the_pillars` in `great_hall.py` |
| `11` | he laughs aloud in the dark hall | 10100 | `he_laughs` in `great_hall.py` |

Two come back by ear: `02` at line 10072, where all of it is gone like a scent on the wind, and `06` at line 10099, where he counts up what he is by day. **Nobody is on them but him:** in this part he hears people
and sees nobody, and no picture knows better than he: no foot, no shadow, no ring on the water, no fountain that runs, no lamp in the palace. `tests/test_wash_stones_two.py` counts the heads.
**Nor may anything look like somebody.** The far doors of the hall had a small round window over each at first: on a phone, in the dark, that was a row of people in hoods behind him. Now they are broad, with panes, and nothing stands over a door or above a pillar but an open lotus; two windows
over the wings of the doors at dusk were first heads, then eyes, and are gone. Whoever changes these looks at them small and with half-closed eyes.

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
| `evening_river.py`, `kitchen.py`, `tamtam.py`, `great_hall.py` | the pictures of its second part: by the river, in the kitchen, on the road, in the hall |
| `stranger_alone.py` | he who is on these, on his feet |
| `lights.py` | the brass lamp, the lanterns, and the light round them |
| `stroke.py` | the one brush stroke beside the sentence that is being read |

What matters on a picture stands between 260 and 440 of its 480 px: on a low phone the sky is cut away first, and the last 24 px lie behind the panel.
`tests/test_wash.py`, `tests/test_wash_stones.py` and `tests/test_wash_stones_two.py` make every picture again and hold it against its file. Who changes a drawing makes its file again with it.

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

In its second part:

- the kitchen: the clay hearth, the pot of copper, which spices they are, the lamp on the shelf
- his cart with its red box and the brown horse; the hills and the fields on the way to his work; which trees stand along the road, and that one sees the palace from it
- how the pillars, the arches and the lotus over each pillar look, and that the arches are scalloped as those of the bath; the seven doors of the hall by day and the three at dusk, their wooden wings, the rail outside
- that he keeps his hat on as he listens, and has it in his hand when he laughs

The rooms, the clothes and the faces are guesses too, and many of the faces are alike.
