"""Diagnostic variant of the trailing-inclusion TV title filter."""
import re

from tv_title_context_filter import PART, TV, disposition
from tv_trailing_inclusion import INCLUDED_ACCESSORY, NEGATED

COMPATIBILITY = re.compile(r"\bfor\s+(?:smart\s+)?tv\b", re.I)


def disposition_with_compatibility_guard(title):
    original = disposition(title)
    if original == "keep":
        return original

    first_part = PART.search(title)
    before = title[:first_part.start()]
    if (TV.search(COMPATIBILITY.sub(" ", before)) and not NEGATED.search(before)
            and INCLUDED_ACCESSORY.match(title, first_part.start())):
        return "keep"
    return original
