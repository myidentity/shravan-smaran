# The keeper's page

Here whoever keeps the app lays the scan of an old printed book before it, has Sarvam's Document AI read it, and sees the scan beside what was read. It is for one person, in English alone, and made for a laptop.

**These files lie beside `page/` and not in it, because `page/` is handed out to everybody.** Every file here, and everything else under `/keeper`, goes through the one gate in [server/keeper.py](../server/keeper.py): whoever has not opened the
keeper's word is answered as if there were no such address. From `/page` it takes the app's letters, colours and paper, and `js/html.js`; those say nothing of it.

| File | What it does |
|---|---|
| `keeper.html` | the empty page and what it loads |
| `main.js` | what is true of the page now, what each press does, and the look at a job every 0.7 seconds while Sarvam reads |
| `screens.js` | its rights, its scan, the price, and what is said while Sarvam reads and when it did not |
| `reading.js` | what was read: each page of the scan with its frames, and beside it the letters, line for line at the same height; and the lines of the book that was made of this very scan |
| `server.js` | what the page asks of the server |
| `keeper.css`, `reading.css` | the look; every colour is a name of `page/css/bench.css` |

What the server answers stands in `server/keeper_desk.py` and `server/keeper_tells.py`, the road to Sarvam in `book/read_scan.py`, what is kept in `book/scans.py`.
