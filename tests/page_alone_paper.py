"""The ruler for the screens of the book, which stand on paper: every press there, in its order, large enough and whole; no word on a picture, on another
word or behind the panel; a sign that says how the voice is; Back and the main press at one place. The other screens keep `FITS`."""

HOW = {"heard": ".voice-of.heard-now", "thinks": ".voice-of.thinks-now", "open": ".open-now"}
SILENT = {  # the text has no voice; every other screen says how it is
    "reading_myself", "listened_up_to_here", "reading_without_a_connection", "reading_ahead", "the_end_of_the_text",
}  # fmt: skip
SAYS = {
    "heard": "listening listening_to_a_long_line no_connection no_more_questions_while_listening answered_aloud a_long_answer_aloud not_yet",
    "thinks": "thinking a_long_question_that_is_thought_about no_answer_yet",
    "open": "asking_aloud asking_aloud_before_a_word not_heard a_long_question_aloud asking_aloud_ahead",
}

ON_PAPER = """() => {
  const faults = [], wide = innerWidth, high = parseFloat(getComputedStyle(document.documentElement).getPropertyValue("--seen")) || innerHeight;
  const all = (what) => [...document.querySelectorAll(what)], box = (node) => node.getBoundingClientRect(), near = (a, b) => Math.abs(a - b) <= 1;
  const sheet = document.querySelector(".phone.sheet");
  if (!sheet) return ["it does not stand on paper"];
  if (document.documentElement.scrollWidth > wide) faults.push("wider than the phone");
  const wall = box(document.querySelector(".wall")), crown = box(document.querySelector(".crown")), low = innerHeight <= 740;
  const isIn = (node) => { const b = box(node), page = node.closest(".page"); return !page || (b.bottom > box(page).top && b.top < box(page).bottom); };

  const presses = all("button, textarea").filter(isIn), name = (press) => press.dataset.press ?? "field";
  for (const press of presses) {
    const { left, right, top, bottom, width, height } = box(press);
    if (width < 43.9 || height < 43.9) faults.push(`${name(press)} is small: ${width} x ${height}`);
    if (!press.closest(".page") && (left < 6 || right > wide - 6 || top < 0 || bottom > high)) faults.push(`${name(press)} is cut off`);
    const word = press.querySelector(".word-on"); // the ring round an open microphone is wider than its press, and may be
    if (word && (box(word).left < left + 4 || box(word).right > right - 4 || press.scrollWidth > press.clientWidth + 1)) faults.push(`${name(press)} is too narrow for its word`);
    for (const other of presses) {
      const b = box(other);
      if (other !== press && !other.contains(press) && left < b.right - 0.5 && b.left < right - 0.5 && top < b.bottom - 0.5 && b.top < bottom - 0.5) faults.push(`${name(press)} lies over ${name(other)}`);
    }
  }
  const [back] = presses, first = box(back);
  if (!["leave", "back"].includes(name(back)) || !near(first.left, 8) || !near(first.top + first.height / 2, low ? 27 : 31)) faults.push(`Back is not at its place: ${first.left}, ${first.top + first.height / 2}`);
  const main = all(".main, .at-main").filter((press) => !press.closest(".page")), room = low ? 12 : 16;
  const line = document.querySelector(".wall > .with-others"), quiet = line && box(line).height > 0 ? box(line) : null; // her club's name may stand under the main press
  if (quiet && (quiet.height < 47.9 || quiet.top < box(main[0]).bottom + 3 || quiet.bottom > high + 0.5 || line.scrollWidth > line.clientWidth + 1)) faults.push("no room for the line under the main press");
  if (main.length !== 1 || (!quiet && !near(high - box(main[0]).bottom, room))) faults.push(`${main.length} main presses, ${main[0] && high - box(main[0]).bottom} above the foot`);
  if (!near(wall.bottom, high)) faults.push(`the panel ends at ${wall.bottom}`);

  const picture = document.querySelector(".moment .pic"), until = picture ? Math.min(box(picture).top < box(document.querySelector(".moment")).top ? box(document.querySelector(".moment")).top : box(picture).top, wall.top) : wall.top;
  const stand = all(".field:not(.page) :is(p, h1, small)").filter((words) => words.innerText.trim() && box(words).height > 0);
  for (const words of stand) {
    const scrolls = words.closest(".told"), b = box(words), bottom = scrolls ? Math.min(b.bottom, box(scrolls).bottom) : b.bottom;
    if (b.top < crown.bottom - 8 && !scrolls) faults.push(`behind what stands at the top: ${words.innerText}`);
    if (bottom > until + 0.5) faults.push(`on the picture, or behind the panel: ${words.innerText}`);
    if (words.scrollWidth > words.clientWidth + 1) faults.push(`cut at the side: ${words.innerText}`);
    if (stand.some((other) => other !== words && !other.contains(words) && !words.contains(other) && !other.closest(".leaf") && !scrolls && box(other).top < b.bottom - 2 && b.top < box(other).bottom - 2 && box(other).left < b.right && b.left < box(other).right)) faults.push(`over other words: ${words.innerText}`);
  }
  const top = Math.min(...all(".wall > *").map(box).filter(({ height }) => height > 0).map((b) => b.top)) - wall.top;
  if (top > 18) faults.push(`the panel is empty for ${top} px at its top`);
  for (const words of all(".wall :is(p, h1)")) {
    if (words.closest(".told") || box(words).height === 0) continue; // an answer is scrolled
    if (box(words).top < wall.top || box(words).bottom > high) faults.push(`out of the panel: ${words.innerText}`);
  }
  for (const picture of document.images) if (picture.complete && picture.naturalWidth === 0) faults.push("a broken image");
  return faults;
}"""


def signs(page):
    """What the screen says of the voice, by its signs."""
    return [how for how, sign in HOW.items() if page.locator(sign).count()]


def sign_of(name):
    """What it has to say: one thing, and nothing where the book stands still or over the text."""
    said = next((how for how, names in SAYS.items() if name in names.split()), None)
    return [] if said is None or name in SILENT else [said]
