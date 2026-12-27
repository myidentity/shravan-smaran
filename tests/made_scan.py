"""PDFs that are made up, as small as they can be, and what their keeper says of them."""

import hashlib
import io

from PIL import Image

RIGHTS = {
    "name": "Koti Chennaya",
    "writer": "Panje Mangesh Rao",
    "died": "1937",
    "died_at": "https://en.wikipedia.org/wiki/Panje_Mangesh_Rao",
    "lies_at": "https://archive.org/details/dli.osmania.3186",
    "rights": "Wikimedia Commons marks the file made from it Public domain.",
    "rights_at": "https://commons.wikimedia.org/wiki/File:Koti_Chennaya.pdf",
    "language": "kn",
}


def a_pdf(pages=5, shade=200):
    """So many pages of 440 by 680 dots; another `shade` is another file."""
    first, *others = (Image.new("L", (440, 680), (shade + number) % 256) for number in range(pages))
    made = io.BytesIO()
    first.save(made, "PDF", save_all=True, append_images=others, resolution=72)
    return made.getvalue()


def a_locked_pdf():
    """It asks for a password: what stands for the owner's and the user's fits no word at all."""
    rows = [b"<< /Type /Catalog /Pages 2 0 R >>", b"<< /Type /Pages /Kids [3 0 R] /Count 1 >>", b"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 100 100] >>",
            b"<< /Filter /Standard /V 1 /R 2 /O <" + b"41" * 32 + b"> /U <" + b"42" * 32 + b"> /P -4 >>"]  # fmt: skip
    made, places = b"%PDF-1.4\n", []
    for number, row in enumerate(rows, start=1):
        places.append(len(made))
        made += b"%d 0 obj\n%s\nendobj\n" % (number, row)
    table = b"".join(b"%010d 00000 n \n" % place for place in places)
    end = b"trailer\n<< /Size 5 /Root 1 0 R /Encrypt 4 0 R /ID [<00> <00>] >>\nstartxref\n%d\n%%%%EOF" % len(made)
    return made + b"xref\n0 5\n0000000000 65535 f \n" + table + end


def name_of(pdf):
    return hashlib.sha256(pdf).hexdigest()[:12]
