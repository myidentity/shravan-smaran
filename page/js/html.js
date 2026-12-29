// Markup from templates, and putting it on the page without replacing what stands there already.

class Markup {
  constructor(text) {
    this.text = text;
  }
}

const SPECIAL = { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" };

function written(value) {
  if (value === null || value === undefined || value === false || value === true) return "";
  if (value instanceof Markup) return value.text;
  if (Array.isArray(value)) return value.map(written).join("");
  return String(value).replace(/[&<>"']/g, (letter) => SPECIAL[letter]);
}

/** html`<p>${name}</p>`: whatever is put in is escaped, unless it is markup made here. */
export function html(strings, ...values) {
  const text = strings.map((part, k) => part + (k < values.length ? written(values[k]) : "")).join("");
  return new Markup(text.replace(/>\s+</g, "><").trim());
}

/** Makes the inside of `place` look like `markup`. A node that is still wanted stays the same node. `more` may add to what is wanted before. */
export function put(place, markup, onNew = () => {}, more = () => {}) {
  const wanted = document.createElement("template");
  wanted.innerHTML = markup.text;
  more(wanted.content);
  match(place, wanted.content, onNew);
}

// Two buttons are the same only if they do the same thing.
const nameOf = (node) => node.dataset?.key ?? node.dataset?.press ?? "";
const alike = (a, b) => a.nodeName === b.nodeName && nameOf(a) === nameOf(b);

function match(place, wanted, onNew) {
  let here = place.firstChild;
  for (const want of [...wanted.childNodes]) {
    let found = here;
    while (found && !alike(found, want)) found = found.nextSibling;
    if (!found) {
      place.insertBefore(want, here);
      if (want.nodeType === Node.ELEMENT_NODE) announce(want, onNew);
      continue;
    }
    while (here !== found) {
      const gone = here;
      here = here.nextSibling;
      gone.remove();
    }
    here = found.nextSibling;
    renew(found, want, onNew);
  }
  while (here) {
    const gone = here;
    here = here.nextSibling;
    gone.remove();
  }
}

function announce(node, onNew) {
  if (node.matches("button")) onNew(node);
  node.querySelectorAll("button").forEach(onNew);
}

function renew(node, want, onNew) {
  if (node.nodeType !== Node.ELEMENT_NODE) {
    if (node.data !== want.data) node.data = want.data;
    return;
  }
  for (const { name } of [...node.attributes]) if (!want.hasAttribute(name)) node.removeAttribute(name);
  for (const { name, value } of [...want.attributes]) if (node.getAttribute(name) !== value) node.setAttribute(name, value);
  match(node, want, onNew);
}
