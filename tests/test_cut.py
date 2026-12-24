from book.cut import FROZEN, SOURCE, cut, numbered, read_rows

PAGE = """{{शीर्ष
 | वर्ष = १९३६}}


'''शीर्षक'''

एक वाक्य. दुसरे वाक्य! तिसरे ? त्याने सुरुवात केली:

"चौथे म्हणजे काय ?' भिकाने विचारले. तो म्हणाला, 'पाचवे.' [[पान|दुवा]] सहावे   आहे. 'सातवे' नाही
आठवे रे-' असे तो म्हणाला.

{{तळटीप}}
[[वर्ग:कथा]]
"""


def test_the_title_is_line_one_and_the_markup_is_gone():
    lines = cut(PAGE)
    assert lines[0] == "शीर्षक"
    assert not any(mark in line for line in lines for mark in ("{{", "}}", "[[", "]]", "'''", "वर्ग"))


def test_one_sentence_a_line_with_the_closing_quotation_mark():
    assert cut(PAGE)[1:] == [
        "एक वाक्य.",
        "दुसरे वाक्य!",
        "तिसरे ?",
        "त्याने सुरुवात केली:",
        "\"चौथे म्हणजे काय ?'",
        "भिकाने विचारले.",
        "तो म्हणाला, 'पाचवे.'",
        "दुवा सहावे आहे.",
        "'सातवे' नाही",
        "आठवे रे-' असे तो म्हणाला.",
    ]


def test_an_opening_quotation_mark_goes_with_what_follows():
    assert cut("'''ट'''\n\nनाही. 'पाप करू नको!'") == ["ट", "नाही.", "'पाप करू नको!'"]


def test_the_cut_is_the_same_twice_and_the_same_as_the_frozen_file():
    source = SOURCE.read_text(encoding="utf-8")
    assert numbered(cut(source)) == numbered(cut(source))
    assert numbered(cut(source)).encode("utf-8") == FROZEN.read_bytes()


def test_nothing_of_the_book_is_lost_in_the_cut():
    """Every letter of the page's own text stands in the lines, in its order."""
    source = SOURCE.read_text(encoding="utf-8")
    body = source.split("'''", 1)[1].split("{{", 1)[0].replace("'''", "")
    assert "".join("".join(cut(source)).split()) == "".join(body.split())


def test_rows_are_read_back_by_number():
    assert read_rows("1\tअ\n2\tब\n") == {1: "अ", 2: "ब"}


def test_a_stop_inside_a_number_or_a_word_does_not_end_the_sentence():
    assert cut("'''ट'''\n\nतो ३.५ मैल गेला. परत आला.") == ["ट", "तो ३.५ मैल गेला.", "परत आला."]
