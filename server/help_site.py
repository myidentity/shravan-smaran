"""Where the help is: a site of its own that says how the app is used, for whoever is new or lost. The app knows its address from an option and nothing else of it, and without one no page speaks of help."""

from urllib.parse import urlsplit

from book.sarvam import Plain


def checked(given):
    """The address as the pages take it, with a stroke at its end: each language but English is a folder in it (`page/js/help.js`). Nothing where none was given."""
    address = (given or "").strip()
    if not address:
        return ""
    parts = urlsplit(address)
    if parts.scheme not in ("http", "https") or not parts.netloc or parts.query or parts.fragment or any(letter.isspace() for letter in address):
        raise Plain(f"--help-site takes the address of the help, like https://example.org/help/: “{address}” is none.")
    return address.rstrip("/") + "/"
