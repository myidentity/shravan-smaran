// The phone's own way of sending something on. It opens only in the tap itself, so whatever is to be sent has to be there before.

/** A card of the night as plain words: its headline, the book's sentence, the address of the app. False where the phone has no such way, or refuses it. */
export async function sendCard(card) {
  return false;
}

/** Whether a card can be sent from here: there is a sheet, and the card is the book's. What she asked herself goes nowhere. */
export const canSendCard = (card) => false;
