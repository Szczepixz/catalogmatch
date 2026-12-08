"""Experimental extension of the frozen television title filter."""
import re

from tv_title_context_filter import PART, TV, disposition

ACCESSORY = r"(?:remote(?:\s+control)?|stand)"
INCLUDED_ACCESSORY = re.compile(
    rf"{ACCESSORY}(?:\s*(?:&|and)\s*{ACCESSORY})?\s+included\b", re.I
)
NEGATED = re.compile(r"\b(?:no|without)\s+(?:(?:a|the)\s+)?$", re.I)


def disposition_with_trailing_inclusion(title):
    original = disposition(title)
    if original == "keep":
        return original

    first_part = PART.search(title)
    before = title[:first_part.start()]
    if (TV.search(before) and not NEGATED.search(before)
            and INCLUDED_ACCESSORY.match(title, first_part.start())):
        return "keep"
    return original
