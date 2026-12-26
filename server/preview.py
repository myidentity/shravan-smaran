"""What a messenger shows for an address of this app: a name, a sentence and one picture, the same for every page. It never says at which address it stands: a club's address is the
key to the club, so there is no `og:url` and nothing of the club, also where no club has that link."""

import re

NAME = "Shravan Smaran"
SAYS = "A book that reads to you, shows you each moment, and answers when you are lost."
PICTURE = "/page/preview.png"  # made by page/preview.py
WIDE, HIGH = 1200, 630
A_HOST = re.compile(r"[A-Za-z0-9.:-]{1,253}")  # the request's own word for this server, and anybody can write it: nothing else gets into a page

WORDS = f"""<meta name="description" content="{SAYS}">
<meta property="og:type" content="website">
<meta property="og:site_name" content="{NAME}">
<meta property="og:title" content="{NAME}">
<meta property="og:description" content="{SAYS}">
"""
END_OF_HEAD = "</head>"


def lines_of(host, behind_a_proxy):
    """`host`: the request's `Host`. The picture needs a whole address; where the host is none, its lines are left out."""
    if not host or not A_HOST.fullmatch(host):
        return WORDS
    scheme = "https" if behind_a_proxy else "http"  # the proxy in front of this server is the one that has the certificate
    return f"""{WORDS}<meta property="og:image" content="{scheme}://{host}{PICTURE}">
<meta property="og:image:width" content="{WIDE}">
<meta property="og:image:height" content="{HIGH}">
<meta name="twitter:card" content="summary_large_image">
"""


def with_preview(page, host, behind_a_proxy):
    """The page with these lines at the end of its head; one without a head as it is."""
    return page.replace(END_OF_HEAD, lines_of(host, behind_a_proxy) + END_OF_HEAD, 1)
