"""Offline diagnostic for exact model-like title tokens in projected monitor offers."""

import re

from deterministic_baseline import IDENTIFIER_FIELDS, TRANSPORT, canonical_text, identifier


# Keep punctuation inside a code. Do not recover a shorter base from a suffix.
TOKEN = re.compile(r"[\w]+(?:[./-][\w]+)*")
RESOLUTION = re.compile(r"\d+(?:x\d+)+[a-z]*")


def title_codes(offer):
    text = TRANSPORT.sub(" ", canonical_text(offer["title"] or ""))
    return {
        token for token in TOKEN.findall(text)
        if re.search(r"[a-z].*\d", token)
        and sum(char.isdigit() for char in token) >= 2
        and not RESOLUTION.fullmatch(token)
    }


def conflicting_fields(offer, reference):
    """Name disagreements only where each side supplies one usable identifier."""
    for field in IDENTIFIER_FIELDS:
        left_status, left = identifier(offer[field])
        right_status, right = identifier(reference[field])
        if left_status == right_status == "available" and left != right:
            yield field


def field_conflict(offer, reference):
    return any(conflicting_fields(offer, reference))


def suggest(offer, catalog):
    """Return at most one label and the evidence disposition for this catalog."""
    codes = title_codes(offer)
    if not codes:
        return [], "no_query_code"
    matches = []
    overlap = False
    for label, reference in catalog.items():
        other = title_codes(reference)
        if codes & other:
            overlap = True
            if codes == other and not field_conflict(offer, reference):
                matches.append(label)
    if len(matches) == 1:
        return matches, "unique_agreement"
    if matches:
        return [], "multiple_references"
    return [], "conflicting_evidence" if overlap else "no_shared_code"
