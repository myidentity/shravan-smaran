// The phone's own way of sending something on, and what stands in for it where there is none. Its sheet opens only in the tap itself: whatever is to be sent has to be there
// before, and nothing is awaited before `navigator.share`. All words go in `text`: of a text and an address in two pieces some messengers drop one.

export const FILE = "shravan-smaran.png";

/** What this phone can do with a picture: "file": its sheet takes it; "words": its sheet takes words only; "none": it has no sheet. */
export function wayOfThisPhone() {
  if (!navigator.share) return "none";
  const like = new File(["a picture"], FILE, { type: "image/png" });
  try {
    return navigator.canShare?.({ files: [like] }) ? "file" : "words";
  } catch {
    return "words";
  }
}

/** Opens the sheet with these words, and with the picture if there is one: "sent"; "closed", when she has closed it, or it is still open from the tap before; "refused". */
export async function send(text, file = null) {
  try {
    await navigator.share(file ? { files: [file], text } : { text });
    return "sent";
  } catch (problem) {
    return ["AbortError", "InvalidStateError"].includes(problem?.name) ? "closed" : "refused";
  }
}

/** Gives the picture to the phone, to be kept among its files. Whether it was, no page is told: some messengers' own browsers save nothing. */
export function keep(url) {
  const link = Object.assign(document.createElement("a"), { href: url, download: FILE });
  document.body.append(link);
  link.click();
  link.remove();
}

/** True when the words are where the phone keeps what is copied, false where it does not let the page do that. */
export async function copy(text) {
  try {
    await navigator.clipboard.writeText(text);
    return true;
  } catch {
    return false;
  }
}

let refuses = false; // the sheet of this phone has refused plain words: it is not offered again

/** A card of the night as plain words: its headline, the book's sentence, the address of the app, and never that of the page: at a club's it is the club's key. False where the phone
 * has no such way, or refuses it. */
export async function sendCard(card) {
  if (!canSendCard(card)) return false;
  const how = await send([card.title, card.quote, location.origin].filter(Boolean).join("\n"));
  refuses = how === "refused";
  return !refuses;
}

/** Whether a card can be sent from here: there is a sheet, and the card is the book's. What she asked herself goes nowhere. */
export const canSendCard = (card) => Boolean(navigator.share) && !refuses && card?.from === "night";
