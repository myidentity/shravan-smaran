// The browser's own bar takes the colour of the screen that is shown: the tree's, or the paper's where the book is read.

/** After each drawing. The colour is the one that the sheet of colours names for this screen (`--bar`), as the browser has worked it out. */
export function colourBar(app) {
  const phone = app.querySelector(".phone");
  if (!phone) return;
  const colour = getComputedStyle(phone).outlineColor;
  for (const meta of document.querySelectorAll('meta[name="theme-color"]')) if (meta.content !== colour) meta.content = colour;
}
