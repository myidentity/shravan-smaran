"""Sarvam's prices, in ONE place. Read on Sarvam's price page (sarvam.ai/api-pricing), pay as you go, in rupees.

When a price changes, change it here and change the date.
"""

PRICES_READ_ON = "2026-12-25"

# bulbul:v4-flash, text to speech
SPEECH_RS_PER_1000_CHARACTERS = 2.00

# saaras:v4, speech to text ("Real-time" on the price page), by the second
HEARING_RS_PER_MINUTE = 0.49

# sarvam-105b, chat. Input the answer reports as cached costs less (Rs 0.25); counting it at
# the full price keeps the printed cost at or above the true one.
SARVAM_105B_RS_PER_MILLION_TOKENS_IN = 10.00
SARVAM_105B_RS_PER_MILLION_TOKENS_OUT = 25.00

# sarvam-105b-conversations, chat (docs.sarvam.ai, Pricing): the same prices as sarvam-105b
CONVERSATIONS_RS_PER_MILLION_TOKENS_IN = 10.00
CONVERSATIONS_RS_PER_MILLION_TOKENS_OUT = 25.00

# sarvam-prism, decisions (docs.sarvam.ai, Pricing): only what goes in is billed, the state once a request
PRISM_RS_PER_MILLION_TOKENS_IN = 4.00

# embeddinggemma-2, a text as numbers (docs.sarvam.ai, Embeddings API, read 2026-12-26): only what goes in is billed
VECTORS_RS_PER_MILLION_TOKENS_IN = 2.00

# sarvam-vision, Document AI: Parse, a scan as text (docs.sarvam.ai, Pricing, read 2026-12-27), by the page. Whether a page that could not be read is billed is not said there
SCAN_RS_PER_PAGE = 0.50

# mayura:v1, translation (docs.sarvam.ai, Pricing, "Translate (formal and colloquial)", read 2026-12-28), by the character that goes in. Only `tests/aloud.py` asks it
TRANSLATION_RS_PER_1000_CHARACTERS = 2.00


def speech_cost(characters):
    return characters * SPEECH_RS_PER_1000_CHARACTERS / 1000


def hearing_cost(seconds):
    return seconds * HEARING_RS_PER_MINUTE / 60


def sarvam_105b_cost(tokens_in, tokens_out):
    return (
        tokens_in * SARVAM_105B_RS_PER_MILLION_TOKENS_IN + tokens_out * SARVAM_105B_RS_PER_MILLION_TOKENS_OUT
    ) / 1_000_000


def conversations_cost(tokens_in, tokens_out):
    return (
        tokens_in * CONVERSATIONS_RS_PER_MILLION_TOKENS_IN + tokens_out * CONVERSATIONS_RS_PER_MILLION_TOKENS_OUT
    ) / 1_000_000


def prism_cost(tokens_in):
    return tokens_in * PRISM_RS_PER_MILLION_TOKENS_IN / 1_000_000


def vectors_cost(tokens_in):
    return tokens_in * VECTORS_RS_PER_MILLION_TOKENS_IN / 1_000_000


def scan_cost(pages):
    return pages * SCAN_RS_PER_PAGE


def translation_cost(characters):
    return characters * TRANSLATION_RS_PER_1000_CHARACTERS / 1000


def rupees(amount):
    return f"Rs {amount:.4f}"
