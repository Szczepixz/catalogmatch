"""Diagnostic post-retrieval TV title filter. Keeping a candidate never accepts it."""
import re

PART = re.compile(
    r"\b(?:remote(?: control)?|stand|pedestal|mount legs?|main board|input board|"
    r"t[ -]con board|power supply|cables?|power cord|speaker set|control button|"
    r"backlight strips?|led strips?|wi[ -]?fi module|usb camera)\b", re.I)
TV = re.compile(r"\b(?:tv|hdtv|uhdtv|television)\b", re.I)
INCLUSION = re.compile(r"\b(?:with|includes?|including|plus)\b|\bw/|\+", re.I)

def disposition(title):
    part = PART.search(title)
    if not part:
        return "keep"
    before = title[:part.start()]
    tv = TV.search(before)
    if tv and INCLUSION.search(before[tv.end():]):
        return "keep"
    return "suppress"
