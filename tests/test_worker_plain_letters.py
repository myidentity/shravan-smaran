"""The ear writes some English questions with a capital on every word. The check judges those otherwise, so they are
written plainly before anybody sees them.
"""

import pytest

from worker.plain_letters import plain_letters

NAMES = ["Shyam", "Bayo", "Vat Savitri"]


@pytest.mark.parametrize(
    ("heard", "plain"),
    [
        ("Why a Banyan Tree?", "Why a banyan tree?"),
        ("What Is Bayo?", "What is Bayo?"),
        ("Why Does Shyam's Mother Keep The Vat Savitri?", "Why does Shyam's mother keep the Vat Savitri?"),
        ("Do I Know Him?", "Do I know him?"),
        ("Why a banyan tree?", "Why a banyan tree?"),
        ("Who is Shyam?", "Who is Shyam?"),
        ("Was she born in Palgad?", "Was she born in Palgad?"),
        ("Bayo", "Bayo"),
        ("Yes.", "Yes."),
        ("ಬಯೋ ಅಂದರೆ ಏನು?", "ಬಯೋ ಅಂದರೆ ಏನು?"),
        ("", ""),
    ],
)
def test_capitals_on_every_word_go_and_names_keep_theirs(heard, plain):
    assert plain_letters(heard, NAMES) == plain
