"""What must be true of every screen of a club, measured from outside of the page's own code; and whose words stand on it."""

import json
import re

from tests.milestones import says_no_night
from tests.page_server import PAGE

FITS = """(free) => {
  const faults = [], wide = innerWidth, high = innerHeight;
  const box = (node) => node.getBoundingClientRect(), shows = (node) => node && box(node).height > 0, all = (what) => [...document.querySelectorAll(what)].filter(shows);
  const over = (a, b) => a.left < b.right - 1 && b.left < a.right - 1 && a.top < b.bottom - 1 && b.top < a.bottom - 1;
  if (document.documentElement.scrollWidth > wide) faults.push("wider than the phone");
  const presses = all("button, input");
  for (const press of presses) {
    const { left, right, top, bottom, width, height } = box(press), name = press.dataset.press ?? press.id;
    if (width < 48 || height < 48) faults.push(`${name} is small: ${width} x ${height}`);
    if (left < 6 || right > wide - 6 || top < 0 || bottom > high) faults.push(`${name} is cut off`);
    if (press.matches("button") && press.innerText.trim() && press.scrollWidth > press.clientWidth + 1) faults.push(`${name} is too narrow for its word`);
    for (const other of presses) if (other !== press && over(box(press), box(other))) faults.push(`${name} over ${other.dataset.press ?? other.id}`);
  }
  const wall = box(document.querySelector(".wall")), edge = box(document.querySelector(".crown .edge")).bottom;
  if (wall.bottom > high + 1) faults.push("the wall hangs out");
  const main = all(".main, .at-main"), tabs = document.querySelector(".tabs");
  const stands = (tabs ? box(tabs).top : high) - main.at(-1)?.getBoundingClientRect().bottom, room = tabs ? (high > 740 ? 14 : 12) : high > 740 ? 20 : 16;
  const line = document.querySelector(".wall > :is(.with-others, .who-reads)"), under = line && line.getBoundingClientRect(), quiet = under && under.height > 0; // what may stand under the main press
  if (quiet && (under.top < main.at(-1).getBoundingClientRect().bottom + 3 || under.bottom > (document.querySelector(".tabs")?.getBoundingClientRect().top ?? high) + 1)) faults.push("no room for the line under the main press");
  if (!free && (main.length !== 1 || (!quiet && Math.abs(stands - room) > 1))) faults.push(`${main.length} main presses, ${stands}`);
  const roots = Math.max(edge - 8, ...all(".crown .voice .lamp").map((lamp) => box(lamp).bottom));
  if (roots > wall.top + 1) faults.push("the roots hang over the wall");
  const heads = all(".wall .person, .riser .person, .second-row .person").map((one) => box(one).top);
  if (Math.min(high, ...heads) < edge - 12) faults.push("somebody stands behind the tree");
  const texts = all(".field p:not(.counted), .field h1"), low = Math.min(wall.top, ...all(".wall .person").map((one) => box(one).top));
  for (const p of texts) {
    if (box(p).top < roots - 2 && !p.matches(".plank")) faults.push(`behind the roots: ${p.innerText}`);
    if (box(p).bottom > (p.matches(".plank") ? wall.top : low + 2)) faults.push(`behind somebody, or the wall: ${p.innerText}`);
    const leaf = p.closest(".leaf");
    if (leaf && (box(p).top < box(leaf).top || box(p).bottom > box(leaf).bottom)) faults.push(`off the leaf: ${p.innerText}`);
    if (texts.some((other) => other !== p && over(box(other), box(p)))) faults.push(`over each other: ${p.innerText}`);
  }
  for (const board of all(".plank b, .counted")) if (box(board).top < edge - 6) faults.push("a board behind the tree");
  for (const board of all(".plank, .counted")) for (const drawn of all(".wall .stands, .wall .person")) if (over(box(board), box(drawn))) faults.push("a board over somebody");
  const names = all(".riser .its-name");
  for (const name of names) if (box(name).top < roots - 2 || box(name).bottom > wall.top) faults.push(`a name is hidden: ${name.innerText}`);
  for (const words of all(".wall p, .wall h1, .crown p, .crown h1, .wall li > span")) {
    if (words.closest(".told")) continue; // it scrolls
    const { top, bottom, left, right } = box(words), place = words.closest(".wall") ? wall : box(document.querySelector(".crown"));
    if (top < place.top - 1 || bottom > place.bottom + 1 || left < 0 || right > wide) faults.push(`out of its place: ${words.innerText}`);
    if (!words.matches(".where") && words.scrollWidth > words.clientWidth + 1) faults.push(`cut: ${words.innerText}`);
  }
  const written = all(".wall > p, .wall > h1, .wall li > b, .wall li > span, .wall nav, .wall .progress, .wall .told, .this-book");
  for (const one of written) if (written.some((other) => other !== one && over(box(one), box(other)) && !one.contains(other) && !other.contains(one))) faults.push(`written over: ${one.innerText || one.className}`);
  for (const drawn of document.querySelectorAll("[role=img], button, input, [role=group]")) {
    if (!(drawn.getAttribute("aria-label") || drawn.innerText || "").trim()) faults.push(`nothing is read out of ${drawn.outerHTML.slice(0, 60)}`);
  }
  return [...new Set(faults)];
}"""

PIECES = """() => {
  const said = [], walk = document.createTreeWalker(document.getElementById("app"), NodeFilter.SHOW_TEXT);
  while (walk.nextNode()) if (walk.currentNode.data.trim()) said.push(walk.currentNode.data.trim());
  for (const node of document.querySelectorAll("#app [aria-label], #app [placeholder]"))
    for (const name of ["aria-label", "placeholder"]) if (node.getAttribute(name)) said.push(node.getAttribute(name));
  return said;
}"""


def everything(page):
    """All that can be read on this screen, and all that is read out, piece by piece."""
    return says_no_night(page.evaluate(PIECES))


def _leaves(value):
    if isinstance(value, str):
        return [value]
    return [leaf for one in (value.values() if isinstance(value, dict) else value) for leaf in _leaves(one)]


def sentences(code):
    """A pattern for each sentence of the blocks of words which these screens may use."""
    words = json.loads((PAGE / "words" / f"{code}.json").read_text(encoding="utf-8"))
    parts = [part for leaf in _leaves([words[block] for block in ("together", "club_page", "starting", "alone", "cards", "svaram", "letters", "leaving", "clubs", "open_club")]) for part in {leaf, *leaf.split(" ")[:2], leaf.split(" ", 1)[-1]} if part == leaf or leaf == words["alone"]["book"]]
    parts += words["app"].split()
    parts += [part.strip(" ,.:;") for part in parts]
    return {re.compile(re.sub(r"\\\{\w+\\\}", ".+", re.escape(part.replace("\u00a0", " ")))) for part in parts}


def strange(pieces, code, typed):
    """What stands there and is neither one of the words nor something that somebody typed or that the book says."""
    known = sentences(code)

    def is_known(piece):
        if piece in typed or piece.isdigit() or any(one.fullmatch(piece) for one in known):
            return True
        parts = re.split(r"(?<=[.:;,।]) |\u2060", piece)
        return len(parts) > 1 and all(is_known(part.strip(" ,.:;")) for part in parts)

    return [piece for piece in (one.replace("\u00a0", " ") for one in pieces) if not is_known(piece)]
