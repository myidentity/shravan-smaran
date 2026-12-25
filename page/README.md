# The page

What the browser gets: plain HTML, CSS and JavaScript modules, without a framework and without a build step.

- `index.html`: one small file, the same for every club. The club's link is the last part of the address.
- `words/`: the app's own words, one file a language.
- `css/look.css`: the colours of the light and the dark look, by name.
- `js/main.js`: the beginning; `js/club.js`: what the page knows, and how sound, microphone and call keep in step with it;
  `js/presses.js`: what each button does; `js/view.js` and `js/screens/`: one function for each screen.
- `js/rest.js`: when a call that nobody uses is let go.
- `js/socket.js`: the line to the server; `js/call.js`: the call; what they say to each other: `server/MESSAGES.md`.

Two pages share these parts: `index.html` for a club, and `alone.html` for whoever opens the bare address and reads alone.

- `css/bench.css`: the look of the second, its colours by name; `css/older.css`: the same colours for a browser without `light-dark()`;
  `css/alone.css`: what longer texts, a real field and a phone's keyboard need beside it.
- `js/alone/main.js`: the beginning; `model.js`: where she is and what brings the server there; `numbers.js`: her place and her furthest line, by the
  server's own rule; `presses.js`: what each button does; `view.js` and `screens/`: one function for each screen.
- `js/alone/eyes.js`: which lines stand on the screen, when it has stood still, and that she stays at her line; `fits.js`: a long sentence on a low phone.
- `js/alone/talk.js`: a question aloud; `question.js`: the steps of a question, aloud or in writing; `said.js`: an answer that is said on a press.
- `js/alone/controls.js`: the phone's own controls; `line.js`: the line to the server; `parts.js`: the drawings.
