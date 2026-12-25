"""Nobody's words in a log. The app's own lines hold ids and kinds. LiveKit, its plugins and Sarvam's kit may put
what was heard or answered into a line, an extra field or an error's text; of theirs only the place and the kind of
error go through.
"""

import logging

OURS = ("worker", "server")
KITS = ("livekit", "livekit.agents", "livekit.plugins.sarvam", "sarvamai", "httpx", "asyncio")
USUAL_FIELDS = frozenset(vars(logging.makeLogRecord({}))) | {"message", "asctime"}


class WithoutWords(logging.Filter):
    def filter(self, record):
        if record.name.split(".")[0] in OURS:
            return True
        kind = record.exc_info[0].__name__ if record.exc_info and record.exc_info[0] else ""
        record.msg, record.args = f"{record.module}:{record.lineno} {kind}".rstrip(), ()
        record.exc_info = record.exc_text = record.stack_info = None
        for name in set(vars(record)) - USUAL_FIELDS:
            delattr(record, name)
        return True


def keep_words_out(handlers=None):
    """Put the filter before these handlers (all of the process, if none are named), and let the kits say less."""
    for handler in logging.getLogger().handlers if handlers is None else handlers:
        if not any(isinstance(there, WithoutWords) for there in handler.filters):
            handler.addFilter(WithoutWords())
    for name in KITS:
        logging.getLogger(name).setLevel(logging.WARNING)
