"""The ruler for the ink of the letters: a sign that stands over or under them may be cut off by the box in which the words scroll, or that lets only so many rows be seen, although the row itself has its room there. Kannada's
and Hindi's stand higher than any Latin letter."""

CUT = """() => {
  const faults = new Set(), pen = document.createElement("canvas").getContext("2d");
  const walk = document.createTreeWalker(document.getElementById("app"), NodeFilter.SHOW_TEXT);
  for (let node = walk.nextNode(); node; node = walk.nextNode()) {
    if (!node.data.trim() || node.parentElement.closest("svg")) continue;
    const style = getComputedStyle(node.parentElement), clips = [];
    for (let one = node.parentElement; one && one.id !== "app"; one = one.parentElement) {
      const how = getComputedStyle(one);
      if (how.display !== "inline" && (how.overflowY !== "visible" || how.overflowX !== "visible") && !one.matches(".phone, main, .page")) clips.push(one);
    }
    if (!clips.length) continue;
    pen.font = `${style.fontStyle} ${style.fontWeight} ${style.fontSize} ${style.fontFamily}`;
    const range = document.createRange();
    const rows = new Map(); // by the top of each row: what stands in it
    for (const word of node.data.matchAll(/\\S+/g)) {
      range.setStart(node, word.index); range.setEnd(node, word.index + word[0].length);
      const box = range.getClientRects()[0];
      if (box && box.height) rows.set(Math.round(box.top), { box, words: `${rows.get(Math.round(box.top))?.words ?? ""} ${word[0]}` });
    }
    for (const { box, words } of rows.values()) {
      const { fontBoundingBoxAscent: ascent, actualBoundingBoxAscent: over, actualBoundingBoxDescent: under } = pen.measureText(words), foot = box.top + ascent;
      for (const one of clips) {
        const shown = one.getBoundingClientRect(), moved = one.scrollTop > 0, how = getComputedStyle(one), counts = how.webkitLineClamp !== "none";
        const top = shown.top, bottom = shown.bottom - parseFloat(how.clipPath.match(/^inset\\(0px 0px ([\\d.]+)px/)?.[1] ?? 0);
        if (counts && foot > bottom && foot - over < bottom - 0.6) faults.add(`${one.className} shows ${(bottom - foot + over).toFixed(1)} of a row that is not to be seen: ${words.trim().slice(0, 30)}`);
        if (foot < top || foot > bottom) continue; // it is out of sight, whole
        const isLast = counts || one.scrollHeight <= one.clientHeight + 1;
        if ((!moved && foot - over < top - 0.6) || (isLast && foot + under > bottom + 0.6)) faults.add(`${one.className || one.tagName} cuts ${(top - foot + over).toFixed(1)} over, ${(foot + under - bottom).toFixed(1)} under: ${words.trim().slice(0, 30)}`);
      }
    }
  }
  return [...faults];
}"""


def cut_signs(page):
    """What is cut off on this screen, but for what is only read out: nobody sees that."""
    return [one for one in page.evaluate(CUT) if not one.startswith("read-out ")]
