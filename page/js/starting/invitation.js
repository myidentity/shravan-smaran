// The invitation to a club, which somebody sends to people they know: a sentence with their own first name and the club's, and the club's address. The address is put
// together from the link alone, never taken from the page's own: there a secret may stand. Nobody else's name goes with it.

/** What an invitation is made of: `say` the words, `name` who invites, `club` its name, `link` the long part of its address. */
export const sentence = ({ say, name, club }) => say.starting("invitation", { name, club });
export const addressOf = (link) => `${location.origin}/c/${encodeURIComponent(link)}`;

/** Opens the phone's own way of sending. To be called in the tap, or shortly after it: an iPhone refuses it later. "sent"; "closed", when she has closed it;
 * "none", where there is none or it refuses. Whatever it is but "sent", the letter with `copy` is what is left. */
export async function invite(invitation) {
  try {
    await navigator.share({ text: sentence(invitation), url: addressOf(invitation.link) });
    return "sent";
  } catch (problem) {
    return problem?.name === "AbortError" ? "closed" : "none";
  }
}

/** Puts the sentence and the address where the phone keeps what is copied. False where it does not let the page do that. */
export async function copy(invitation) {
  try {
    await navigator.clipboard.writeText(`${sentence(invitation)}\n${addressOf(invitation.link)}`);
    return true;
  } catch {
    return false;
  }
}
