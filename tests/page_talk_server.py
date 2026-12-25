"""A stand-in for the server of a club whose people talk: the page of a club that reads together, and the talk as `server/MESSAGES.md` has it."""

from aiohttp import web

from tests.page_server import FIRST, PAGE, StandInServer, a_night, somebody

NUMBER = 8812734551
ME = 2
NAMES = ("Rajesh", "Asha", "Meera", "Nikhil", "Kavya", "Ramesh", "Sana", "Dev", "Venkatalakshmi", "Joseph", "Tara", "")

# The book's screens with a place for the invitation, for as long as those in `page/` are only a beginning.
A_BEGINNING = "<p>${club.night?.text(club.line)}</p>${invitation(club, say)}"
BOOK = """
import { html } from "../../html.js";
import { levelOf } from "../../alone/fits.js";
import { button, crown, foot, frame } from "../../alone/screens/frame.js";
import { invitation } from "../talk/screens.js";

function words(club) {
  const { night, line } = club;
  const key = `book ${line} ${innerWidth} ${innerHeight}`;
  const level = levelOf(key);
  const beside = (n, most) => level <= most && night?.has(n) && html`<p data-key="${n}">${night.text(n)}</p>`;
  return html`<section class="field words with-reader fits-${level}" data-fits="${key}" data-key="field">${beside(line - 1, 1)}
    <p class="now" data-key="${line}"><b>${night?.text(line)}</b></p>${beside(line + 1, 0)}</section>`;
}
const screen = (press, word) => (club, say) => frame({
  crown: crown({ voice: "wide", row: button({ press: "leave", sign: "back", label: say("label.back"), kind: "round" }) }),
  field: words(club),
  wall: invitation(club, say) || foot(club.state.may_discuss && button({ press: "discuss", word: say("stop_and_talk") }), button({ press, word: say(word), kind: "main" })),
});
export const listening = screen("pause", "stop");
export const stopped = screen("go_on", "and_then");
"""


def a_club(many, away=0, here="room"):
    """`many` people with this reader among them, `away` of them still with the book. This reader came second."""
    others = [(colour, name) for colour, name in enumerate(NAMES) if colour + 1 != ME][: many - 1]
    places = [here] * (len(others) - away) + ["reading"] * away
    return [somebody(colour + 1, name, colour, place, inviter=colour == 0) for (colour, name), place in zip(others, places, strict=True)]


class TalkServer(StandInServer):
    """This reader is number 2 of the club, as the stand-in for the call has it."""

    def __init__(self, folder, night=None):
        super().__init__(folder, night or a_night(seconds_a_line=6.3))
        self.all_here, self.speaks_up = False, True
        self.new_words = {"en": {}, "kn": {}}

    # Steering

    def opens(self, *, by=1, line=FIRST, invited_ms=0, number=NUMBER):
        """Somebody has opened a talk; to be told with `tell_state`."""
        self.discussion = {"number": number, "line": line, "by": by, "open_ms": 0, "invited_ms": invited_ms}
        return self

    def ends(self, why):
        self.tell_state(discussion=None, over=why)

    # Serving

    def _more_addresses(self, app):
        app.router.add_get("/page/js/together/screens/book.js", self._book)

    async def _page(self, _):
        return web.FileResponse(PAGE / "together.html")

    async def _book(self, _):
        real = (PAGE / "js/together/screens/book.js").read_text(encoding="utf-8")
        return web.Response(text=BOOK if A_BEGINNING in real else real, content_type="text/javascript")

    def state(self):
        return {**super().state(), "all_here": self.all_here, "speaks_up": self.speaks_up}
