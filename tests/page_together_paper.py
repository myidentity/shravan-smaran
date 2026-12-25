"""What must be true of every screen of a club on which the book is read: it is one sheet of paper, the sentence is the largest thing on it, the picture of its
moment lies under no word, and every press of the list stands on the panel, large enough and with nothing over it. The other screens have a ruler of their
own (`page_together_fits.py`)."""

from tests.page_browser import LOW, PHONE, SMALL
from tests.page_together_presses import OF_A_QUESTION, ON_THE_PANEL, presses_of, sign_of

SIZES = (PHONE, LOW, (412, 915), (360, 640), SMALL)
SMALLEST = 44  # px: a press, high and wide

PAPER = """({ presses, sign, smallest }) => {
  const faults = [], wide = innerWidth, high = innerHeight, sheet = document.querySelector("main.sheet");
  if (!sheet) return ["the book does not stand on its sheet"];
  const box = (node) => node.getBoundingClientRect(), shows = (node) => box(node).height > 0 && box(node).width > 0 && getComputedStyle(node).visibility === "visible";
  const all = (what, from = sheet) => [...from.querySelectorAll(what)].filter(shows), words = (node) => node.innerText.trim() || node.className;
  const over = (a, b) => a.left < b.right - 1 && b.left < a.right - 1 && a.top < b.bottom - 1 && b.top < a.bottom - 1;
  if (document.documentElement.scrollWidth > wide) faults.push("wider than the phone");
  if (document.querySelector("#app .edge, #app .voice, #app .lamp, #app .view, #app .lean, #app .stands")) faults.push("a piece of the tree or its wall is left");

  // the presses: those of the list, no other, each large enough, whole and free
  const buttons = all("button"), said = buttons.map((one) => [one.dataset.press, one.getAttribute("aria-label") ?? one.innerText.trim()]);
  if (JSON.stringify(said) !== JSON.stringify(presses)) faults.push(`the presses are ${JSON.stringify(said)} and not ${JSON.stringify(presses)}`);
  for (const press of buttons) {
    const { left, right, top, bottom, width, height } = box(press), name = press.dataset.press;
    if (width < smallest || height < smallest) faults.push(`${name} is small: ${width} x ${height}`);
    if (left < 6 || right > wide - 6 || top < 0 || bottom > high) faults.push(`${name} is cut off`);
    if (press.scrollWidth > press.clientWidth + 1) faults.push(`${name} is too narrow for its word`);
    for (const other of buttons) if (other !== press && over(box(press), box(other))) faults.push(`${name} over ${other.dataset.press}`);
    const there = document.elementFromPoint((left + right) / 2, (top + bottom) / 2);
    if (!press.contains(there)) faults.push(`something lies on ${name}`);
  }
  const panel = box(sheet.querySelector(".wall")), crown = box(sheet.querySelector(".crown")), main = all(".main, .at-main");
  const room = high > 740 ? 16 : 12;
  if (main.length !== 1 || Math.abs(high - box(main.at(-1)).bottom - room) > 1) faults.push(`${main.length} main presses, ${high - main.at(-1)?.getBoundingClientRect().bottom} from the foot`);
  if (Math.abs(panel.bottom - high) > 1) faults.push("the panel does not end at the foot");

  // the voice's sign, beside Back
  const signs = all(".crown .voice-of");
  if (sign && !signs.some((one) => one.classList.contains(sign))) faults.push(`no sign that it is ${sign}`);
  if (!sign && !all(".voice-of, .open-now").length) faults.push("no sign of what the voice does");
  if (sign && signs.length !== 1) faults.push(`${signs.length} signs`);

  // the words: each in its own part of the sheet, none over another, none on the picture
  const texts = all(".crown p, .field p, .field h1, .field .leaf, .wall p:not(.its-name), .wall h1, .wall .its-name, .wall .meta > *, .wall .word-on").filter((one) => !one.closest(".told") && !one.matches(".notice:empty"));
  const picture = sheet.querySelector(".moment"), seen = picture && { ...box(picture).toJSON(), bottom: panel.top };
  if (!picture) faults.push("no room for the picture");
  for (const one of texts) {
    const at = box(one), part = one.closest(".wall") ? panel : one.closest(".crown") ? crown : null;
    if (part && (at.top < part.top - 1 || at.bottom > part.bottom + 1)) faults.push(`out of its place: ${words(one)}`);
    if (at.left < 0 || at.right > wide + 0.5) faults.push(`beside the phone: ${words(one)}`);
    if (!one.closest(".wall") && at.bottom > panel.top + 0.5) faults.push(`behind the panel: ${words(one)}`);
    if (picture && over(at, seen)) faults.push(`on the picture: ${words(one)}`);
    if (!one.matches(".its-name, .where") && one.scrollWidth > one.clientWidth + 1) faults.push(`cut: ${words(one)}`);
    for (const other of texts) if (other !== one && !one.contains(other) && !other.contains(one) && over(at, box(other))) faults.push(`over each other: ${words(one)}, ${words(other)}`);
  }
  const under = getComputedStyle(sheet.querySelector(".wall"));
  if (/, 0(\\.\\d+)?\\)$/.test(under.backgroundColor) && under.backgroundColor.startsWith("rgba")) faults.push("the picture shows through the panel");
  if (!(Number(under.zIndex) > (Number(getComputedStyle(picture).zIndex) || 0))) faults.push("the picture lies over the panel");

  // the sentence is the largest thing there is
  const size = (one) => parseFloat(getComputedStyle(one).fontSize), now = sheet.querySelector("p.now"), others = texts.filter((one) => !now?.contains(one));
  if (now && others.some((one) => size(one) >= size(now))) faults.push("something is written larger than the sentence");
  if (now && getComputedStyle(now, "::before").borderImageSource === "none") faults.push("the sentence has no stroke");

  // the picture: from edge to edge, its foot behind the panel, no broken one
  for (const pic of all(".moment .pic")) {
    if (Math.abs(box(pic).width - box(sheet).width) > 0.5) faults.push("a bare strip beside the picture");
    if (Math.abs(box(pic).bottom - panel.top - 24) > 0.6) faults.push("its foot does not stand behind the panel");
  }
  for (const image of sheet.querySelectorAll("img")) if (image.getAttribute("alt") !== "" || (image.complete && !image.naturalWidth)) faults.push("a broken image, or one that is read out");

  // who has the book, and how far each of them is: no dot on a face, a name or another dot
  const people = all(".who li, .caller .face, .caller h1, .caller .about"), dots = all(".place-of");
  for (const dot of dots) {
    if (people.some((one) => over(box(dot), box(one)))) faults.push("a dot on somebody");
    if (dots.some((other) => other !== dot && Math.hypot(box(dot).x - box(other).x, box(dot).y - box(other).y) < 8)) faults.push("a dot hides another");
    if (box(dot).left < 0 || box(dot).right > wide) faults.push("a dot is cut off");
  }
  for (const [k, one] of people.entries()) if (box(one).right > wide || people.some((other, n) => n !== k && over(box(one), box(other)))) faults.push(`somebody over somebody: ${words(one)}`);
  for (const drawn of sheet.querySelectorAll("[role=img], button, [role=dialog]")) if (!(drawn.getAttribute("aria-label") || drawn.innerText || "").trim()) faults.push(`nothing is read out of ${drawn.outerHTML.slice(0, 60)}`);
  return [...new Set(faults)];
}"""


def on_paper(page, name, code, smallest=SMALLEST):
    """What is wrong on this screen as it stands."""
    return page.evaluate(PAPER, {"presses": presses_of(name, code), "sign": sign_of(name), "smallest": smallest})


def is_paper(page, name):
    """Every screen of the book is; a question is drawn where somebody alone asks one, and has the look that it has there."""
    return name in ON_THE_PANEL and (name not in OF_A_QUESTION or page.locator("main.sheet").count() == 1)


BROKEN = """([ruler, what, press, how]) => {
  const button = [...document.querySelectorAll("main button")].find((one) => one.dataset.press === press), kept = button.style.cssText;
  button.style.cssText = how;
  const faults = eval(ruler)(what);
  button.style.cssText = kept;
  return faults;
}"""


def with_a_press_changed(page, name, code, press, how):
    """What the ruler says when one press has this style, in one breath, so that no drawing comes between."""
    return page.evaluate(BROKEN, [PAPER, {"presses": presses_of(name, code), "sign": sign_of(name), "smallest": SMALLEST}, press, how])
