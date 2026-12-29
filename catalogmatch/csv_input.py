"""Validate monitor CSV snapshots while preserving raw cells and byte identity."""

from collections.abc import Iterator
import csv
import hashlib
import io
import re


type Table = tuple[dict[str, dict[str, str]], str]

PRODUCT_FIELDS = {
    "title": "<page title>",
    "manufacturer": "manufacturer",
    "model": "model name",
    "part_number": "manufacturer part number",
    "condition": "condition",
    "response_time": "response time",
    "description": "description",
}
QUOTED_CELL = re.compile(r'(?:^|,)"(?:[^"]|"")*"')


class InvalidCSV(ValueError):
    """The supplied bytes violate the monitor CSV contract."""


def _records(payload: bytes, role: str) -> Iterator[list[str]]:
    # Defer reporting undecodable bytes until we know the logical CSV record.
    text = payload.decode("utf-8-sig", errors="surrogateescape")
    stream = io.StringIO(text, newline="")
    reader = csv.reader(stream, strict=True)
    number = 1
    while True:
        location = f"{role} record {number}"
        start = stream.tell()
        try:
            row = next(reader, None)
        except csv.Error as error:
            raise InvalidCSV(f"{location}: {error}") from None
        if row is None:
            return
        raw = text[start:stream.tell()]
        if re.search(r"[\udc80-\udcff]", raw):
            raise InvalidCSV(f"{location}: invalid UTF-8")
        if "\0" in raw:
            raise InvalidCSV(f"{location}: NUL character")
        if raw.endswith("\r"):
            raise InvalidCSV(f"{location}: expected LF or CRLF")
        # csv.reader accepts literal quotes in unquoted cells even in strict mode.
        if '"' in QUOTED_CELL.sub("", raw):
            raise InvalidCSV(f"{location}: quote in unquoted field")
        yield row
        number += 1


def read_table(payload: bytes, role: str, id_field: str) -> Table:
    """Return records in source order and the SHA-256 digest of the original bytes."""
    if not isinstance(payload, bytes):
        raise TypeError(f"{role}: expected CSV bytes")
    digest = hashlib.sha256(payload).hexdigest()
    rows = _records(payload, role)
    header = [id_field, *PRODUCT_FIELDS]
    if next(rows, None) != header:
        raise InvalidCSV(f"{role} record 1: expected header {','.join(header)}")

    products = {}
    for number, row in enumerate(rows, start=2):
        location = f"{role} record {number}"
        if len(row) != len(header):
            raise InvalidCSV(f"{location}: expected {len(header)} fields, got {len(row)}")
        key, *values = row
        if not key or key != key.strip() or re.search(r"[\x00-\x1f\x7f-\x9f]", key):
            raise InvalidCSV(f"{location}: invalid {id_field}")
        if key in products:
            raise InvalidCSV(f"{location}: duplicate {id_field}")
        if not any(value.strip() for value in values):
            raise InvalidCSV(f"{location}: missing product evidence")
        products[key] = dict(zip(PRODUCT_FIELDS.values(), values, strict=True))
    if not products:
        raise InvalidCSV(f"{role} record 2: expected at least one product")
    return products, digest
